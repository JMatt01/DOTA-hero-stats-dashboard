"""
Pull hero stats from OpenDota (/heroStats) and save a snapshot to Supabase.

Each run adds one new snapshot (same timestamp on every row from that run), so
running it on a schedule builds up a history you can chart over time.

Setup:
  pip install requests supabase python-dotenv
  Copy .env.example to .env and fill in your Supabase URL and secret key.
  Run supabase_schema.sql in the Supabase SQL editor first.
Run:
  python collect_hero_stats.py
"""

import os
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv
from supabase import create_client

API_URL = "https://api.opendota.com/api/heroStats"
RANK_BRACKETS = range(1, 9)   # 1 Herald ... 8 Immortal
BATCH_SIZE = 500              # rows per upsert call


def fetch_hero_stats():
    r = requests.get(API_URL, timeout=30)
    r.raise_for_status()
    data = r.json()
    if not isinstance(data, list) or not data:
        raise RuntimeError("Unexpected response from /heroStats")
    return data


def transform(raw, snapshot_at):
    """Turn the raw API list into rows for the three Supabase tables."""
    heroes, rank_rows, pro_rows = [], [], []

    for h in raw:
        hero_id = h["id"]
        heroes.append({
            "hero_id": hero_id,
            "name": h.get("localized_name"),
            "primary_attr": h.get("primary_attr"),
            "attack_type": h.get("attack_type"),
            "roles": h.get("roles") or [],
        })

        for b in RANK_BRACKETS:
            picks, wins = h.get(f"{b}_pick"), h.get(f"{b}_win")
            if picks is None or wins is None:
                continue
            rank_rows.append({
                "snapshot_at": snapshot_at,
                "hero_id": hero_id,
                "rank_bracket": b,
                "picks": int(picks),
                "wins": int(wins),
            })

        if "pro_pick" in h or "pro_win" in h or "pro_ban" in h:
            pro_rows.append({
                "snapshot_at": snapshot_at,
                "hero_id": hero_id,
                "pro_pick": int(h.get("pro_pick") or 0),
                "pro_win": int(h.get("pro_win") or 0),
                "pro_ban": int(h.get("pro_ban") or 0),
            })

    return heroes, rank_rows, pro_rows


def upsert(client, table, rows, on_conflict):
    for i in range(0, len(rows), BATCH_SIZE):
        client.table(table).upsert(rows[i:i + BATCH_SIZE], on_conflict=on_conflict).execute()
    print(f"{table}: {len(rows)} rows saved")


def main():
    load_dotenv()
    url = os.environ["SUPABASE_URL"]
    key = os.environ["SUPABASE_SECRET_KEY"]
    client = create_client(url, key)

    raw = fetch_hero_stats()
    print(f"Fetched {len(raw)} heroes. Fields on first hero: {sorted(raw[0].keys())}")

    snapshot_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    heroes, rank_rows, pro_rows = transform(raw, snapshot_at)

    if not rank_rows:
        raise RuntimeError(
            "No rank bracket fields (1_pick, 1_win, ...) found. "
            "Check the field list printed above against the OpenDota docs."
        )

    # heroes must be saved first because the other tables reference it
    upsert(client, "heroes", heroes, "hero_id")
    upsert(client, "hero_rank_stats", rank_rows, "snapshot_at,hero_id,rank_bracket")
    if pro_rows:
        upsert(client, "hero_pro_stats", pro_rows, "snapshot_at,hero_id")

    print(f"Done. Snapshot at {snapshot_at}")


if __name__ == "__main__":
    main()