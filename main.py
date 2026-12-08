#!/usr/bin/env python3
"""The Daily Solana Research Formula - entry writer.

Writes the formula text to /output/entry.txt (gate: 1-600 UTF-8 chars).
Pure stdlib, no network, no secrets, no files read from outside the repo.
"""

import os

ENTRY = (
    "SOL-DAILY-LOOP (WIB): 07:00 scan, 12:00 re-check, 21:00 recap. "
    "1) INGEST: Birdeye API price/vol24h, Jupiter Price v6 quote, "
    "Helius DAS + Solscan API holders/tx/whale>$50k, LunarCrush social mentions. "
    "2) SCORE: vol24h +40% vs 7d avg AND holders +5% AND locked liq = ACTION; "
    "vol up alone = noise, skip. "
    "3) ALERT: Telegram bot, severity info/warn/action; dedupe token+signal, "
    "4h cooldown, quiet 23:00-06:00 action-only. "
    "4) FAIL-SAFE: 3x retry, Birdeye down\u2192Jupiter fallback, "
    "missing data\u2192skip+log loudly, 10 req/s. "
    "Quiet day: thresholds -25%, accumulation; "
    "volatile day: cooldown 1h, severity+1."
)


def main() -> None:
    assert 1 <= len(ENTRY) <= 600, f"entry length {len(ENTRY)} out of gate"
    assert ENTRY.strip(), "entry must not be only whitespace"
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as f:
        f.write(ENTRY)


if __name__ == "__main__":
    main()
