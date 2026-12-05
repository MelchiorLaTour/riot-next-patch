-- Jungler results per rank tier and per Riot player group, pooled and per patch.
-- Study window is fixed: patches 26.20-26.23 (we design 26.24). Remakes never reach these tables.
WITH m AS (
  SELECT DISTINCT match_id, patch, rank_tier FROM lol_jungle.matches
  WHERE patch IN ('26.20', '26.21', '26.22', '26.23')
),
-- Each match counts in its tier and its Riot group, both pooled ('all') and for its own patch.
scoped AS (
  SELECT m.match_id, s.level, s.name, p AS patch
  FROM m,
  UNNEST([
    STRUCT('tier' AS level, m.rank_tier AS name),
    STRUCT('group' AS level,
           CASE WHEN m.rank_tier IN ('Iron', 'Bronze', 'Silver', 'Gold') THEN 'Average'
                WHEN m.rank_tier IN ('Platinum', 'Emerald', 'Diamond') THEN 'Skilled'
                ELSE 'Elite' END AS name)
  ]) AS s,
  UNNEST(['all', m.patch]) AS p
),
totals AS (SELECT level, name, patch, COUNT(*) AS matches FROM scoped GROUP BY 1, 2, 3),
picks AS (
  SELECT level, name, s.patch, LOWER(j.champion) AS champ,
         COUNT(*) AS games, COUNTIF(j.win) AS wins,
         AVG(j.gold_diff_15) AS gold_diff_15, AVG(j.cs_15) AS cs_15
  FROM scoped s
  JOIN (SELECT DISTINCT * FROM lol_jungle.junglers) j USING (match_id)
  GROUP BY 1, 2, 3, 4
),
bans AS (
  SELECT level, name, s.patch, LOWER(b.champion) AS champ, COUNT(DISTINCT b.match_id) AS banned
  FROM scoped s JOIN lol_jungle.bans b USING (match_id)
  GROUP BY 1, 2, 3, 4
)
SELECT level, name, patch, champ, matches,
       IFNULL(games, 0) AS games, IFNULL(wins, 0) AS wins, IFNULL(banned, 0) AS banned,
       gold_diff_15, cs_15
FROM picks FULL OUTER JOIN bans USING (level, name, patch, champ)
JOIN totals USING (level, name, patch)
