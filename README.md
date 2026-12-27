# Riot Next Patch: what if I designed the jungle for 26.24?

[![Patch 26.24 Notes: Jungle Edition](docs/patch-notes.png)](https://melchiorlatour.github.io/riot-next-patch/)

**[Read the patch notes](https://melchiorlatour.github.io/riot-next-patch/)** · **[Results: me vs Riot](RESULTS.md)** · **[Stats](STATS.md)**

I collected 70,448 ranked games, held every jungler to Riot's own published balance lines, and wrote the patch I would have shipped. I locked it before comparing it to the champions Riot picked for the real 26.24.

**The short version**

- **5 buffs, 0 nerfs:** Hecarim, Lee Sin, Nidalee, Pantheon and Qiyana.
- **Riot picked none of my five.** However, two of its picks (Briar and Nocturne) were on my watchlist, in the same direction.
- **The pick I would fight for is Qiyana.** She is last out of 67 junglers at 42.5%.

## How it works

1. **Collect.** `collect.py` pulls Ranked Solo/Duo matches from the Riot API on GitHub Actions and stores them in BigQuery.
2. **Judge.** `analysis.sql` and `report.py` compare each jungler to [Riot's balance framework](RIOT_PATCH_PROCESS.md), with a 95% range so luck does not get a buff.
3. **Learn.** `report_history.py` and `change_types.py` check what past buffs and nerfs did to win rates in 2026.
4. **Ship.** I locked the changes, compaired them to Riot's picks, then wrote it all up.

Collection is finished, so nothing runs on a timer anymore. The full dataset is in [dataset/](dataset/), without player names or IDs. To rerun the past changes check: `python change_types.py`.

## Want to see everything?

[Champion dossiers](DOSSIERS.md) · [Item check](ITEMS.md) · [Charts for each rank](charts/) · [Rule output with the full watchlist](results/rule_output.md)

---

Riot Next Patch isn't endorsed by Riot Games and doesn't reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
