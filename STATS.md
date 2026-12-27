# Stats: the numbers behind the patch

This is the data I mainly used to decide who gets a buff, what kind, and who gets left alone.

## The sample

- **70,448 matches** from the public Riot API, Ranked Solo/Duo, NA, patches 26.1 to 26.23. Remakes are out.
- **24,588 of them** are from 26.20 to 26.23. These decided who gets changed. The older ones were used to learn from past buffs and nerfs.
- At least 750 matches for every rank tier in each of the last four patches, so Iron counts as much as Diamond.
- A jungler is whoever carries Smite.

## The rule

I used the lines Riot published in its [Champion Balance Framework](RIOT_PATCH_PROCESS.md), so I was not inventing my own definiton of weak.

- **Buff:** win rate under 49%.
- **Nerf:** win rate over 54.5% in Iron to Gold or 54% in Platinum to Diamond, and lower than that if the champion gets banned a lot.
- **My extra condition:** at least 100 games, and the whole 95% range has to be past the line. The 95% range is where the real win rate probably sits once you account for luck.

## Who passed the bar

![Win rates of buffed and watched junglers](docs/decisions.png)

<table>
<tr><th>Champion</th><th>Ranks</th><th>Games</th><th>Win rate</th><th>95% range</th><th>Ban rate</th></tr>
<tr><td>Qiyana</td><td>Iron to Gold</td><td>251</td><td>39.4%</td><td>33.6% to 45.6%</td><td>1.5%</td></tr>
<tr><td>Qiyana</td><td>Platinum to Diamond</td><td>393</td><td>43.3%</td><td>38.5% to 48.2%</td><td>9.4%</td></tr>
<tr><td>Nidalee</td><td>Iron to Gold</td><td>116</td><td>37.1%</td><td>28.8% to 46.1%</td><td>0.2%</td></tr>
<tr><td>Pantheon</td><td>Platinum to Diamond</td><td>102</td><td>39.2%</td><td>30.3% to 48.9%</td><td>3.8%</td></tr>
<tr><td>Lee Sin</td><td>Iron to Gold</td><td>454</td><td>43.8%</td><td>39.3% to 48.4%</td><td>1.4%</td></tr>
<tr><td>Hecarim</td><td>Platinum to Diamond</td><td>484</td><td>44.4%</td><td>40.1% to 48.9%</td><td>7.3%</td></tr>
</table>

Win rate by patch, all ranks together, with games in brackets. Hecarim was back over 50% in 26.23, wich is why he is my least confident pick.

<table>
<tr><th>Champion</th><th>26.20</th><th>26.21</th><th>26.22</th><th>26.23</th><th>All four</th></tr>
<tr><td>Qiyana</td><td>47.2% (229)</td><td>38.5% (221)</td><td>41.9% (241)</td><td>42.3% (175)</td><td>42.5% (866)</td></tr>
<tr><td>Pantheon</td><td>40.0% (55)</td><td>45.2% (93)</td><td>46.4% (69)</td><td>48.4% (64)</td><td>45.2% (281)</td></tr>
<tr><td>Nidalee</td><td>52.2% (90)</td><td>42.2% (90)</td><td>48.5% (68)</td><td>41.8% (98)</td><td>46.0% (346)</td></tr>
<tr><td>Lee Sin</td><td>47.3% (321)</td><td>47.1% (331)</td><td>48.1% (403)</td><td>45.5% (345)</td><td>47.1% (1,400)</td></tr>
<tr><td>Hecarim</td><td>52.4% (334)</td><td>43.3% (270)</td><td>42.2% (303)</td><td>52.6% (308)</td><td>47.9% (1,215)</td></tr>
</table>

## What kind of buff works

I compared win rate in the two patches before each 2026 change to the two patches starting with it. A buff that touched two things counts in both rows.

<table>
<tr><th>What the buff included</th><th>Cases</th><th>Win rate went up</th><th>Average change</th><th>After removing normal drift</th></tr>
<tr><td>Base stats</td><td>9</td><td>8 of 9</td><td>+3.3 pts</td><td>+1.5 pts (± 2.7)</td></tr>
<tr><td>Cooldown or cost</td><td>7</td><td>4 of 7</td><td>+1.2 pts</td><td>+0.8 pts (± 3.2)</td></tr>
<tr><td>Ability damage</td><td>21</td><td>9 of 21</td><td>+0.3 pts</td><td>-0.5 pts (± 2.0)</td></tr>
</table>

The last column matters the most. Weak champions tend to climb back on their own, so I removed the drift that untouched champions showed. Base stats still come out on top, but the range includes zero. It is a lean, not proof.

**Qiyana is the exception.** She went from 48.9% (325 games) to 40.3% (462 games) after her 26.21 Q nerf, one of the biggest drops of the year, so I gave back part of that instead. Only half, because she is banned in 28.8% of Master+ games.

## Watchlist

<table>
<tr><th>Champion</th><th>Ranks</th><th>Games</th><th>Win rate</th><th>95% range</th><th>Ban rate</th><th>Leaning</th></tr>
<tr><td>Briar</td><td>Iron to Gold</td><td>878</td><td>53.5%</td><td>50.2% to 56.8%</td><td>22.2%</td><td>Nerf</td></tr>
<tr><td>Cho'Gath</td><td>Platinum to Diamond</td><td>614</td><td>56.2%</td><td>52.2% to 60.1%</td><td>10.6%</td><td>Nerf</td></tr>
<tr><td>Kha'Zix</td><td>Iron to Gold</td><td>373</td><td>44.8%</td><td>39.8% to 49.9%</td><td>1.1%</td><td>Buff</td></tr>
<tr><td>Nocturne</td><td>Iron to Gold</td><td>732</td><td>46.2%</td><td>42.6% to 49.8%</td><td>9.1%</td><td>Buff</td></tr>
</table>

## Riot's jungle picks in my data

Riot's own notes also nerf Ekko (for mid) and Darius (no role given), so I did not count those two as jungle changes.

<table>
<tr><th>Champion</th><th>Riot</th><th>My rule said</th><th>My win rate (games)</th></tr>
<tr><td>Briar</td><td>Nerf</td><td>Watchlist, nerf</td><td>52.9% (1,421)</td></tr>
<tr><td>Wukong</td><td>Nerf</td><td>Not flagged</td><td>50.9% (1,797)</td></tr>
<tr><td>Nocturne</td><td>Buff</td><td>Watchlist, buff</td><td>48.3% (1,139)</td></tr>
<tr><td>Ivern</td><td>Mixed</td><td>Not flagged</td><td>49.1% (346)</td></tr>
<tr><td>Shaco</td><td>Mixed</td><td>Not flagged</td><td>51.8% (1,098)</td></tr>
</table>

## What this data can't tell you

- The size of each buff (5 health per level, 20 base health) is my own estimate. The data shows who is weak, not how much health fixes it.
- Pantheon and Nidalee are on small samples, 102 and 116 games.
- A match's rank is the rank of the player I found it through, so it is an aproximation.
- Past changes come from the League wiki and were read with AI. A few lines of Riot's real 26.24 were pulled in by accident with them. No calculation used them, and I removed them before locking my patch.
- NA only, no pro play, and correlation is not causation.

## Dig deeper

[All win rates](results/jungle_winrates.csv), [win rate history](results/champion_history.csv), [champion dossiers](DOSSIERS.md), [item check](ITEMS.md), [full rule output](results/rule_output.md), [raw dataset](dataset/)
