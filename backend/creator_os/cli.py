"""Command line: creator-os <command>.

  init                      create the database and a default channel
  run [--topic SLUG]        run the production pipeline until it needs approval
  resume RUN_ID             continue a paused or failed run from its last checkpoint
  approve RUN_ID [--privacy unlisted|private] [--publish-at ISO]
                            approve the run's videos and upload them
  reject RUN_ID             finish the run without uploading
  status [RUN_ID]           show runs / one run
  agents                    list agents with their schemas and permissions
  youtube-auth-url          print the OAuth consent URL (web flow)
  analytics                 collect analytics for uploaded videos
  upload-sample FOLDER [--privacy unlisted|private] [--yes]
                            upload a finished sample folder (long form + Shorts)
"""
from __future__ import annotations

import argparse
import json

from .db import Channel, Run, init_db, session
from .logging_setup import setup_logging


def main(argv=None):
    ap = argparse.ArgumentParser(prog="creator-os")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    r = sub.add_parser("run")
    r.add_argument("--topic")
    r.add_argument("--niche", default="")
    sub.add_parser("resume").add_argument("run_id")
    a = sub.add_parser("approve")
    a.add_argument("run_id")
    a.add_argument("--privacy", default="unlisted", choices=["unlisted", "private", "public"])
    a.add_argument("--publish-at")
    sub.add_parser("reject").add_argument("run_id")
    sub.add_parser("status").add_argument("run_id", nargs="?")
    sub.add_parser("agents")
    sub.add_parser("youtube-auth-url")
    sub.add_parser("analytics")
    us = sub.add_parser("upload-sample")
    us.add_argument("folder")
    us.add_argument("--privacy", default="unlisted", choices=["unlisted", "private"])
    us.add_argument("--yes", action="store_true", help="skip the confirmation question")
    args = ap.parse_args(argv)
    setup_logging("WARNING")
    init_db()
    from .orchestrator import graph as orch

    if args.cmd == "init":
        with session() as s:
            if not s.query(Channel).first():
                s.add(Channel(name="My Channel", brand={"name": "Creator OS"}))
        print("initialised")
    elif args.cmd == "run":
        rid = orch.create_run({"topic_slug": args.topic, "niche": args.niche})
        print(json.dumps(orch.execute(rid, fresh=True), indent=2))
    elif args.cmd == "resume":
        print(json.dumps(orch.execute(args.run_id), indent=2))
    elif args.cmd == "approve":
        print(json.dumps(orch.execute(args.run_id, resume={"approved": True, "privacy": args.privacy, "publish_at": args.publish_at}), indent=2))
    elif args.cmd == "reject":
        print(json.dumps(orch.execute(args.run_id, resume={"approved": False}), indent=2))
    elif args.cmd == "status":
        with session() as s:
            if args.run_id:
                r = s.get(Run, args.run_id)
                print(json.dumps({"id": r.id, "status": r.status, "step": r.current_step, "error": r.error}, indent=2))
            else:
                for r in s.query(Run).order_by(Run.created_at.desc()).limit(20):
                    print(r.id, r.status, r.current_step, (r.error or "")[:120])
    elif args.cmd == "agents":
        from .agents.registry import AGENTS

        for a_ in AGENTS:
            print(f"{a_['name']:<22} {a_['status']:<10} {a_['responsibility']}")
    elif args.cmd == "youtube-auth-url":
        from .youtube.client import authorization_url

        print(authorization_url()[0])
    elif args.cmd == "analytics":
        from .agents.distribution import AnalyticsAgent

        print(AnalyticsAgent().run({}, "analytics").model_dump_json(indent=2))
    elif args.cmd == "upload-sample":
        from .samples import SampleError, upload_sample

        try:
            upload_sample(args.folder, args.privacy, confirm=(lambda q: "yes") if args.yes else input)
        except SampleError as e:
            raise SystemExit(f"Not uploaded: {e}")


if __name__ == "__main__":
    main()
