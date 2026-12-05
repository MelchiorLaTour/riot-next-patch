# How Riot decides champion balance changes (research, 2026-12-05)

Sources: Riot dev blogs "Champion Balance Framework" (2019-05), "Balance Framework Update" (2021), "Life of a Patch"; Sheep Esports interview with Phroxzon (2026 direction). Thresholds below are the published ones; no newer public version was found, so they may have changed.

## Player groups (Riot balances each separately)
- **Average:** Gold 1 and below.
- **Skilled:** Platinum 4 to Grandmaster (published before Emerald existed).
- **Elite:** top 0.5% of players (widened from 0.1% because samples were too small). Win rate is NOT used here; ban rate and presence are.
- **Pro play:** presence on the current patch.

## Solo queue "too strong" thresholds
- Average: win rate > 54.5% while ban rate is below the average ban rate (ABR); drops to 52.5% when ban rate >= 5x ABR.
- Skilled: 54% / 52% under the same ban-rate conditions.
- "Too weak" (buff candidate): win rate < 49%.
- Pick+ban presence >= 90% in a patch (or >= 80% in consecutive patches) also flags a champion.

## Process
- Changes come with a target: how much the solo queue win rate should move.
- If over half of recent changes are buffs, Riot also looks for nerfs (stops power creep).
- Riot sometimes changes champions the numbers don't flag (unhealthy playstyle).
- 2026 direction: fewer, more impactful changes per patch; balance roles for power.

## What this means for our project
- Use Riot's groups as the rank grouping and its thresholds as the buff/nerf rule (pending Mel's OK).
- Per-tier charts stay as the descriptive layer; decisions use the grouped data, which has enough games.
