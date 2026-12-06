#!/usr/bin/env python3
"""
Create the Lead Pipeline (and its custom fields) in a GoHighLevel sub-account.

Reads its definition from ../workflows.json so the docs, the JSON schema and
what this script creates can never drift apart.

Modes:
  - Dry-run (default when GHL_API_TOKEN is not set): prints exactly what it
    would create, makes no network calls.
  - Live: with GHL_API_TOKEN and GHL_LOCATION_ID set, creates the custom
    fields and the pipeline via the GoHighLevel v2 API
    (https://services.leadconnectorhq.com).

Usage:
  python3 create_pipeline.py            # dry-run if no token, live if token set
  python3 create_pipeline.py --dry-run  # force dry-run
  python3 create_pipeline.py --live     # force live (errors without token)

No secrets are stored in this repo. Copy .env.example to .env and fill it in
locally; .env is gitignored.
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error

API_BASE = "https://services.leadconnectorhq.com"
API_VERSION = "2021-07-28"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_env_file():
    """Minimal .env loader (no external dependencies)."""
    env_path = os.path.join(ROOT, ".env")
    if os.path.exists(env_path):
        with open(env_path) as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())


def load_pack():
    with open(os.path.join(ROOT, "workflows.json")) as fh:
        return json.load(fh)


def plan(pack):
    """Return (fields, pipelines) to create, straight from workflows.json."""
    fields = pack.get("customFields", [])
    pipelines = pack.get("pipelines", [])
    return fields, pipelines


def print_plan(fields, pipelines):
    print("=== DRY RUN — nothing will be created ===\n")
    print("Custom fields to create:")
    for f in fields:
        print(f"  - {f['key']} ({f['type']})  used by workflows {', '.join(f['usedBy'])}")
    print("\nPipelines to create:")
    for p in pipelines:
        print(f"\n  Pipeline: {p['name']}")
        for i, s in enumerate(p["stages"], start=1):
            print(f"    {i}. {s['name']}")
            print(f"       entry: {s['entry']}")
            print(f"       exit:  {s['exit']}")
    print("\nWorkflows in this pack (built in the GHL workflow builder per docs/):")
    pack = load_pack()
    for w in pack["workflows"]:
        print(f"  - {w['id']}: {w['name']}  (trigger: {w['trigger']['type']})")
    print("\nSet GHL_API_TOKEN and GHL_LOCATION_ID (see .env.example) to run live.")


def api_post(path, token, payload):
    req = urllib.request.Request(
        API_BASE + path,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Version": API_VERSION,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))


def run_live(fields, pipelines, token, location_id):
    print("=== LIVE RUN ===")
    for f in fields:
        payload = {
            "name": f["key"],
            "dataType": f["type"],
            "locationId": location_id,
        }
        try:
            result = api_post("/locations/" + location_id + "/customFields", token, payload)
            print(f"  field created: {f['key']} -> {result.get('customField', {}).get('id', 'ok')}")
        except urllib.error.HTTPError as exc:
            print(f"  field FAILED: {f['key']} ({exc.code} {exc.reason})", file=sys.stderr)
    for p in pipelines:
        payload = {
            "name": p["name"],
            "locationId": location_id,
            "stages": [{"name": s["name"]} for s in p["stages"]],
        }
        try:
            result = api_post("/opportunities/pipelines", token, payload)
            print(f"  pipeline created: {p['name']} -> {result.get('pipeline', {}).get('id', 'ok')}")
        except urllib.error.HTTPError as exc:
            print(f"  pipeline FAILED: {p['name']} ({exc.code} {exc.reason})", file=sys.stderr)
    print("\nNote: GHL workflows themselves are built in the workflow builder;")
    print("this script creates the fields and pipelines they depend on.")


def main():
    parser = argparse.ArgumentParser(description="Create the GHL pipeline pack in a sub-account.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--dry-run", action="store_true", help="print the plan, create nothing")
    group.add_argument("--live", action="store_true", help="create for real (requires token)")
    args = parser.parse_args()

    load_env_file()
    token = os.environ.get("GHL_API_TOKEN")
    location_id = os.environ.get("GHL_LOCATION_ID")

    fields, pipelines = plan(load_pack())

    if args.live and not token:
        print("ERROR: --live requires GHL_API_TOKEN (and GHL_LOCATION_ID) to be set.", file=sys.stderr)
        sys.exit(1)

    if args.dry_run or not token:
        print_plan(fields, pipelines)
    else:
        if not location_id:
            print("ERROR: GHL_LOCATION_ID is not set.", file=sys.stderr)
            sys.exit(1)
        run_live(fields, pipelines, token, location_id)


if __name__ == "__main__":
    main()
