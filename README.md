# Riot Next Patch: designing the next jungle patch from Ranked data

**Question:** if we were shipping the next League of Legends patch, which junglers would we buff or nerf, at each rank?

**Data:** Ranked Solo/Duo (queue 420) games from the last 4 patches, NA, pulled from the public Riot API (match-v5 + timelines, league-v4 for rank tiers). A jungler is any player carrying Smite. Remakes are excluded. Rank tier of a game = tier of the player it was found through (an approximation).

**Pipeline (runs in the cloud, not on a laptop):**
- `collect.py` runs daily on GitHub Actions (`.github/workflows/collect.yml`), keeps only jungler, ban and match rows, and writes them to BigQuery. Raw match files are never stored.
- `extract.py` turns one match + timeline into rows; `load_local.py` was a one-time import of an earlier local pull.
- Tables: `lol_jungle.matches`, `junglers`, `bans`, `match_log`.

**Methods (planned):** win rate per champion per rank tier with Wilson 95% intervals, pick and ban rate, small-sample flags (n < 100 small, n < 20 do not interpret), gold and CS at 15. Correlation, not causation.

**Status:** collecting. Results, tier charts and the patch proposal will be added here.

Not endorsed by Riot Games. This is public API data, not Riot internal data.
