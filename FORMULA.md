# The Daily Solana Research Formula — Full Workflow

All times WIB (UTC+7). The loop runs three times a day and is driven by one
watchlist file (top 50 Solana tokens by 24h volume on Birdeye, refreshed at
each scan). Nothing here needs a paid tier to start; every source below has a
free tier that covers a 50-token watchlist at this cadence.

## 1. Data it reads (named sources, what each contributes)

| Source | What it contributes |
| --- | --- |
| Birdeye API (`/defi/token_overview`, `/defi/price`) | Price, 24h volume, 24h change — the primary price feed |
| Jupiter Price API v6 | Independent SOL/USD quote — fallback when Birdeye is down |
| Helius DAS API (`getAssetsByOwner`, `getTokenAccounts`) | Holder count, holder growth, token accounts per wallet |
| Solscan API (`/account/transactions`, `/token/holders`) | On-chain tx flow, whale transfers, new-holder velocity |
| LunarCrush API (`/coins`, social metrics) | Social mentions, social dominance, Galaxy Score |
| Manual X/Twitter search + Telegram/Discord channel monitor | Narrative check: is the spike tied to a real event or a raid? |

Rate budget: 10 req/s max across all sources, 3 retries with exponential
backoff (1s, 2s, 4s). Birdeye free tier covers ~50 tokens x 3 scans/day
comfortably; Jupiter Price v6 is free and unlimited for quotes.

## 2. The daily loop, in order

### 07:00 WIB — Morning scan (the main pass)

1. Pull Birdeye price + 24h volume for all 50 watchlist tokens.
2. Pull Helius holder counts and Solscan whale transfers (>$50k single
   transfer counts as a whale event).
3. Pull LunarCrush social mentions vs each token's 7-day baseline.
4. Score every token (see §3). Anything scoring ACTION goes to the alert
   router immediately; WARN goes into the 12:00 re-check queue.
5. Write the morning digest to Telegram: top 5 movers, top 3 new-holder
   growers, and any ACTION alerts with the evidence attached.

### 12:00 WIB — Midday re-check

1. Re-pull only the tokens that scored WARN at 07:00 plus any token whose
   price moved ±5% in the last hour (Birdeye 1h change).
2. Re-score. A WARN that confirms (volume still elevated + holders still
   growing) upgrades to ACTION; a WARN that faded is logged as noise and
   dropped.
3. Check the narrative: quick X search for each ACTION candidate — a spike
   with zero social footprint and zero news is treated as suspicious
   (possible wash volume) and downgraded to WARN.

### 21:00 WIB — Evening recap

1. Final pull of the day; score everything once more.
2. Publish the daily recap: winners/losers, signals that fired, signals
   that faded, and the false-positive count (WARNs that never confirmed).
3. Tune: if the false-positive rate for the week is above 40%, raise the
   volume threshold +10 points for the next day; if zero ACTION fired for
   3 straight days, lower thresholds 25% (quiet-day mode, §5).
4. Refresh the watchlist: drop tokens whose 7-day average volume fell below
   $100k, add the top risers by Birdeye 24h volume.

## 3. Noise vs actionable — the scoring rule

A token is **ACTION** only when ALL three hold at the same scan:

- Volume 24h ≥ **+40%** vs its own 7-day average volume, AND
- Holder count **+5%** in 24h (Helius), AND
- Liquidity locked/burned (verified on Solscan: LP burn tx or lock
  contract) — never alert on an unlocked-LP token.

Anything else is noise, with the common patterns named:

- Volume up, holders flat → wash trading or a single whale churning; skip.
- Price up ≥5% in 1h, volume flat → thin-book pump; log only.
- Social mentions +200% but on-chain flat → coordinated raid; watch, no alert.
- Whale inflow >$50k with no holder growth → one wallet accumulating
  quietly; WARN, re-check at 12:00.

## 4. Alerting — raise, route, suppress

- **Raise:** Telegram bot message, one message per (token, signal) pair, with
  the three evidence numbers inline (volume delta, holder delta, LP status).
- **Route by severity:**
  - `info` → daily digest channel only (recap, watchlist changes).
  - `warn` → research group chat, no push notification.
  - `action` → push notification + pinned in the action channel.
- **Suppress repeats:** dedupe key = `token + signal` (e.g.
  `BONK:vol-spike`). After an alert fires, the same key is silenced for a
  **4-hour cooldown**. Quiet hours 23:00–06:00 WIB: only `action` alerts are
  delivered; `warn`/`info` queue until 07:00.
- **Escalation:** an ACTION token that moves a further ±5% within 1 hour of
  the alert fires one follow-up (same key, cooldown waived once).

## 5. Surviving quiet days and violent days

- **Quiet day** (fewer than 3 tokens pass the volume screen): thresholds
  drop 25% (volume +30% vs 7d avg, holders +3.75%), and the scan shifts
  focus to accumulation — wallets adding >$10k/day for 3 straight days,
  even without a price move. Never force alerts to fill the digest.
- **Volatile day** (SOL itself moves ±5% in 1h, or >10 tokens pass the
  screen): cooldown shortens to 1 hour, severity rises one level
  (`warn` → `action`), and the 12:00 re-check runs every 2 hours instead.
- **Regime detection is automatic:** SOL ±5%/1h from the Jupiter quote is
  the switch; no manual toggle.

## 6. Failing safely and loudly

- Birdeye down or rate-limited → fall back to Jupiter Price v6 for quotes
  and skip the volume screen for that scan (log `FEED_DEGRADED`, never
  invent a number).
- Helius/Solscan missing holder data → token scores `unknown`, excluded from
  ACTION, listed in the digest under "unscored (missing data)".
- Any source failing 3 retries → the scan logs `SOURCE_DOWN: <name>` to the
  alert channel so a human notices within the hour; the loop continues with
  the remaining sources.
- Every run writes a one-line JSON log: timestamp, tokens scanned, ACTION /
  WARN / noise counts, sources used, sources failed. A day with zero lines
  in the log means the cron died — that itself pages the operator.
