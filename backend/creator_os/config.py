"""Central configuration. Every value can be set through environment variables
(prefix CREATOR_OS_) or a .env file. Secrets are never hard-coded and never sent
to the frontend."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="CREATOR_OS_", env_file=".env", extra="ignore")

    # --- storage -----------------------------------------------------------
    data_dir: Path = Path("./data")
    database_url: str = ""  # default: sqlite file inside data_dir
    storage_backend: str = "local"  # local | s3
    s3_bucket: str = ""
    s3_prefix: str = "creator-os/"

    # --- security ----------------------------------------------------------
    owner_token: SecretStr = SecretStr("")  # bearer token for the dashboard/API
    encryption_key: SecretStr = SecretStr("")  # Fernet key for tokens/secrets at rest

    # --- LLM providers (ordered fallback chain) ----------------------------
    # claude_code / codex run the official CLIs signed in with YOUR Claude or ChatGPT plan;
    # assistant hands the call to a chat (Claude Desktop, Claude Code, Codex) connected over MCP.
    # Providers that aren't installed or connected are skipped, so the order is safe to keep.
    llm_chain: str = "claude_code,codex,assistant,gemini,openrouter,bedrock,offline"
    gemini_api_key: SecretStr = SecretStr("")
    gemini_model_fast: str = "gemini-2.5-flash"
    gemini_model_smart: str = "gemini-2.5-pro"
    openrouter_api_key: SecretStr = SecretStr("")
    openrouter_model: str = "meta-llama/llama-3.3-70b-instruct:free"
    bedrock_region: str = ""
    bedrock_model: str = ""

    # --- subscription LLMs: official CLIs signed in with your own account ------
    claude_code_command: str = "claude"  # Claude Code CLI; sign in once with `claude` -> /login (Pro/Max plan)
    claude_code_model_fast: str = ""  # e.g. "sonnet"; blank = your Claude Code default
    claude_code_model_smart: str = ""  # e.g. "opus"; blank = your Claude Code default
    claude_code_extra_args: str = ""  # extra CLI flags, space-separated
    codex_command: str = "codex"  # OpenAI Codex CLI; sign in once with `codex login` -> Sign in with ChatGPT
    codex_model_fast: str = ""
    codex_model_smart: str = ""
    codex_extra_args: str = ""
    cli_timeout_s: int = 600  # per call; keep below the agents' 900 s timeout
    # Remove ANTHROPIC_API_KEY / OPENAI_API_KEY / CODEX_API_KEY from the CLI's environment, so it uses
    # your subscription sign-in instead of silently billing an API key.
    subscription_only: bool = True

    # --- chat assistant over MCP (Claude Desktop / Claude Code / Codex) ---------
    assistant_timeout_s: int = 600  # how long a pipeline step waits for the chat to answer before falling back
    assistant_presence_s: int = 300  # the assistant counts as connected if its MCP server called in this recently

    # --- research ------------------------------------------------------------
    verify_source_urls: bool = True  # check that sources cited by CLI/assistant research actually resolve

    # --- media providers ---------------------------------------------------
    tts_chain: str = "kokoro,espeak"
    kokoro_model_path: Path = Path("./models/kokoro.onnx")
    kokoro_voices_path: Path = Path("./models/voices.bin")
    kokoro_voice: str = "am_michael"
    image_chain: str = "motion_graphics"
    research_chain: str = "gemini_grounded,seed_pack"

    # --- cost controls -----------------------------------------------------
    allow_paid_calls: bool = False  # paid model calls disabled until explicitly enabled
    daily_budget_usd: float = 0.0
    monthly_budget_usd: float = 0.0
    # price table, USD per 1M tokens (input, output). Edit to match your contract.
    price_table: dict[str, tuple[float, float]] = Field(
        default_factory=lambda: {
            "gemini-2.5-flash": (0.30, 2.50),
            "gemini-2.5-pro": (1.25, 10.0),
        }
    )
    gemini_free_tier: bool = True  # when true, Gemini calls are recorded at $0 (free tier)
    # Gemini via Google sign-in (OAuth) instead of an API key. Uses the same OAuth client
    # file as YouTube. An API key, if set, takes precedence.
    gemini_redirect_uri: str = ""  # default: youtube_redirect_uri with /api/gemini/oauth/callback
    gemini_oauth_scopes: str = "https://www.googleapis.com/auth/generative-language.retriever"
    gemini_quota_project: str = ""  # default: project_id from the OAuth client file

    # --- YouTube -----------------------------------------------------------
    youtube_client_secrets_file: Path = Path("./secrets/client_secret.json")
    youtube_redirect_uri: str = "http://localhost:8000/api/youtube/oauth/callback"
    youtube_api_key: SecretStr = SecretStr("")  # optional, read-only research calls
    calibration_uploads: int = 3  # first N videos are forced to private/unlisted
    calibration_privacy: str = "unlisted"
    public_publishing_enabled: bool = False

    # --- MCP server (Claude Desktop) -----------------------------------------
    mcp_api_url: str = "http://127.0.0.1:8000"  # the running AI Creator OS server the MCP tools talk to

    # --- rendering ---------------------------------------------------------
    font_dir: Path | None = None  # folder holding the Inter .otf files; see media/graphics.py
    render_workers: int = 4
    fps: int = 30
    long_width: int = 1920
    long_height: int = 1080
    short_width: int = 1080
    short_height: int = 1920

    @property
    def db_url(self) -> str:
        if self.database_url:
            return self.database_url
        self.data_dir.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{(self.data_dir / 'creator_os.db').resolve()}"

    @property
    def gemini_redirect(self) -> str:
        if self.gemini_redirect_uri:
            return self.gemini_redirect_uri
        base = self.youtube_redirect_uri.split("/api/", 1)[0]
        return f"{base}/api/gemini/oauth/callback"

    @property
    def checkpoint_path(self) -> Path:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        return self.data_dir / "checkpoints.db"

    @property
    def media_dir(self) -> Path:
        p = self.data_dir / "media"
        p.mkdir(parents=True, exist_ok=True)
        return p


@lru_cache
def get_settings() -> Settings:
    return Settings()


def reset_settings() -> None:
    get_settings.cache_clear()
