# The Daily Solana Research Formula

[![make.fun · u-cukimbekk-the-daily-solana-research-formula-6210d10f](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)
[![rank](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f/Alim-14-code/u-cukimbekk-the-daily-solana-research-formula-6210d10f-r1/rank.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)
[![reward](https://make.fun/badge/u-cukimbekk-the-daily-solana-research-formula-6210d10f/Alim-14-code/u-cukimbekk-the-daily-solana-research-formula-6210d10f-r1/reward.svg)](https://make.fun/bounty/u-cukimbekk-the-daily-solana-research-formula-6210d10f?utm_source=github&utm_medium=readme&utm_campaign=u-cukimbekk-the-daily-solana-research-formula-6210d10f)

A practical, production-ready AI workflow formula that automates daily
Solana market research and alerting — with named sources, named tools, real
thresholds, and a loop that survives a quiet Sunday as well as a violent one.

`main.py` writes the judged entry (≤ 600 characters) to `/output/entry.txt`.
`FORMULA.md` is the full human-readable workflow; `config.example.json`
holds the exact thresholds so anyone can run the same loop without guessing.

## The formula (the judged text)

> SOL-DAILY-LOOP (WIB): 07:00 scan, 12:00 re-check, 21:00 recap.
> 1) INGEST: Birdeye API price/vol24h, Jupiter Price v6 quote, Helius DAS +
> Solscan API holders/tx/whale>$50k, LunarCrush social mentions.
> 2) SCORE: vol24h +40% vs 7d avg AND holders +5% AND locked liq = ACTION;
> vol up alone = noise, skip.
> 3) ALERT: Telegram bot, severity info/warn/action; dedupe token+signal,
> 4h cooldown, quiet 23:00-06:00 action-only.
> 4) FAIL-SAFE: 3x retry, Birdeye down→Jupiter fallback, missing
> data→skip+log loudly, 10 req/s.
> Quiet day: thresholds -25%, accumulation; volatile day: cooldown 1h,
> severity+1.

## How to use

```bash
python3 main.py            # writes /output/entry.txt (or $OUTPUT_DIR/entry.txt)
cat /output/entry.txt
```

No network, no secrets, no dependencies — pure Python 3.13 stdlib.
See [FORMULA.md](FORMULA.md) for the full daily loop and
[config.example.json](config.example.json) for the thresholds.

## Why this loop works

- **Noise filter with teeth:** volume alone never fires an alert. A token
  only reaches ACTION when volume, holder growth, and locked liquidity agree.
- **Alerting that respects attention:** one dedupe key per token per signal,
  a 4-hour cooldown, and action-only alerts during quiet hours.
- **Fails loudly:** a dead feed falls back to Jupiter, missing data skips the
  token and logs it — the pipeline never silently reports "all quiet".
- **Adaptive by regime:** quiet days lower thresholds 25% and watch
  accumulation; volatile days shorten cooldowns and raise severity.

## Worked example — one alert, end to end

07:00 scan, token `BONK`: Birdeye shows volume 24h +62% vs its 7-day
average; Helius shows holders +7.1% in 24h; Solscan confirms the LP burn
transaction. All three ACTION conditions hold, so the Telegram bot fires
one `action` alert: "BONK ACTION — vol +62% vs 7d avg, holders +7.1%,
LP burned". Dedupe key `BONK:vol-spike` silences repeats for 4 hours. At
08:20 BONK moves a further +6% — one follow-up fires (cooldown waived
once). Had holders been flat, the same +62% volume would have been logged
as noise and skipped — that is the filter doing its job.

## License

MIT — see [LICENSE](LICENSE).
