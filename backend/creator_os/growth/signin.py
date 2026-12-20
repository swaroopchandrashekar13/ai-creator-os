"""A read-only YouTube sign-in per channel, for growth data.

* Asks only for youtube.readonly and yt-analytics.readonly: the token can read a channel's videos, comments and
  analytics, and can't upload, edit, comment or change a setting. A sign-in that comes back with any other YouTube
  permission is refused and not saved.
* Uses the same OAuth client file and the same redirect URI as the upload sign-in, so nothing new has to be added in
  Google Cloud Console. The callback tells the two apart by the sign-in's state.
* Kept apart from the upload sign-in (youtube/client.py): connecting or disconnecting here never touches it.
* One sign-in per channel, stored encrypted as growth_token:<channel id>. Any channel can be connected, Fatal Flaws
  included, because nothing here writes to YouTube."""
from __future__ import annotations

import os
from urllib.parse import parse_qs, urlparse

from .. import secrets_store
from ..config import get_settings
from ..db import GrowthChannel, session, utcnow
from ..logging_setup import get_logger

log = get_logger("growth.signin")

READ_SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]
STATE_NAME = "growth_oauth_state"
TOKEN_PREFIX = "growth_token:"


class NotConnected(RuntimeError):
    pass


class TooMuchAccess(RuntimeError):
    """Google returned more than read access; the sign-in was not saved."""


def _flow(state: str | None = None):
    from google_auth_oauthlib.flow import Flow

    st = get_settings()
    if not st.youtube_client_secrets_file.exists():
        raise NotConnected(f"OAuth client file not found at {st.youtube_client_secrets_file}. See docs/SETUP.md (YouTube).")
    if urlparse(st.youtube_redirect_uri).hostname in ("localhost", "127.0.0.1"):
        os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"  # plain http is allowed only for a loopback redirect
    os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"  # the granted scopes are checked below instead
    flow = Flow.from_client_secrets_file(str(st.youtube_client_secrets_file), scopes=READ_SCOPES, state=state)
    flow.redirect_uri = st.youtube_redirect_uri
    return flow


def authorization_url() -> str:
    """Google's sign-in page for one more channel. include_granted_scopes is off, so the upload permission a channel
    may already have given this app is not folded into the read-only token."""
    flow = _flow()
    url, state = flow.authorization_url(access_type="offline", include_granted_scopes="false", prompt="consent select_account")
    secrets_store.put(STATE_NAME, {"state": state, "code_verifier": getattr(flow, "code_verifier", None)})
    return url


def owns_callback(query: str) -> bool:
    """True when Google's redirect belongs to a growth sign-in started here (its state matches the saved one)."""
    try:
        saved = secrets_store.get(STATE_NAME) or {}
    except Exception:  # noqa: BLE001 - no encryption key: no growth sign-in can be in progress
        return False
    given = (parse_qs(query).get("state") or [""])[0]
    return bool(saved.get("state")) and given == saved["state"]


def check_scopes(granted) -> None:
    if isinstance(granted, str):
        granted = granted.split()
    extra = sorted(s for s in (granted or []) if "youtube" in s and s not in READ_SCOPES)
    if extra:
        raise TooMuchAccess("Google gave this sign-in more than read access (" + ", ".join(s.rsplit("/", 1)[-1] for s in extra)
                            + "), so it was not saved. Connect again; the growth sign-in should only ask to view your YouTube account and analytics.")


def finish_authorization(authorization_response_url: str) -> dict:
    """Exchange Google's code for a read-only token, look up which channel it reads, and save both."""
    saved = secrets_store.get(STATE_NAME) or {}
    if not saved.get("state"):
        raise NotConnected("No growth sign-in in progress. Start again from Settings > Growth data.")
    flow = _flow(state=saved["state"])
    if saved.get("code_verifier"):
        flow.code_verifier = saved["code_verifier"]
    try:
        flow.fetch_token(authorization_response=authorization_response_url)
        check_scopes(flow.oauth2session.token.get("scope") or [])
        c = flow.credentials
        info = channel_of(c)
    finally:
        secrets_store.delete(STATE_NAME)
    secrets_store.put(TOKEN_PREFIX + info["id"], {"token": c.token, "refresh_token": c.refresh_token, "token_uri": c.token_uri,
                                                  "client_id": c.client_id, "client_secret": c.client_secret, "scopes": READ_SCOPES})
    with session() as s:
        ch = s.get(GrowthChannel, info["id"])
        if ch:
            ch.title, ch.handle = info["title"], info["handle"]
        else:
            s.add(GrowthChannel(channel_id=info["id"], title=info["title"], handle=info["handle"]))
    log.info("growth channel connected", extra={"data": {"channel": info["title"]}})
    return info


def channel_of(creds, yt=None) -> dict:
    """The channel a token reads (channels.list mine=true, 1 quota unit)."""
    yt = yt or youtube_for(creds)
    items = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    if not items:
        raise NotConnected("This Google account has no YouTube channel. Connect again and pick the channel's account.")
    sn = items[0].get("snippet", {})
    return {"id": items[0]["id"], "title": sn.get("title", ""), "handle": sn.get("customUrl", "")}


def credentials(channel_id: str):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    data = secrets_store.get(TOKEN_PREFIX + channel_id)
    if not data:
        raise NotConnected(f"Channel {channel_id} has no growth sign-in. Connect it in Settings > Growth data.")
    creds = Credentials(**data)
    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())
        data["token"] = creds.token
        secrets_store.put(TOKEN_PREFIX + channel_id, data)
    return creds


def youtube_for(creds):
    from googleapiclient.discovery import build

    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def analytics_for(creds):
    from googleapiclient.discovery import build

    return build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)


def reporting_for(creds):
    from googleapiclient.discovery import build

    return build("youtubereporting", "v1", credentials=creds, cache_discovery=False)


def channels() -> list[dict]:
    with session() as s:
        return [{"channel_id": c.channel_id, "title": c.title, "handle": c.handle, "connected_at": c.connected_at,
                 "last_collected_at": c.last_collected_at, "last_result": c.last_result or {},
                 "reach_report": bool(c.reach_job_id)}
                for c in s.query(GrowthChannel).order_by(GrowthChannel.connected_at)]


def disconnect(channel_id: str) -> None:
    """Revoke the read-only token at Google (best effort) and delete it. Collected numbers are kept."""
    data = secrets_store.get(TOKEN_PREFIX + channel_id) or {}
    tok = data.get("refresh_token") or data.get("token")
    if tok:
        try:
            import httpx

            httpx.post("https://oauth2.googleapis.com/revoke", data={"token": tok}, timeout=10)
        except Exception as e:  # noqa: BLE001
            log.warning("growth token revoke failed", extra={"data": {"error": str(e)}})
    secrets_store.delete(TOKEN_PREFIX + channel_id)
    with session() as s:
        ch = s.get(GrowthChannel, channel_id)
        if ch:
            s.delete(ch)


def mark_collected(channel_id: str, result: dict) -> None:
    with session() as s:
        ch = s.get(GrowthChannel, channel_id)
        if ch:
            ch.last_collected_at, ch.last_result = utcnow(), result
