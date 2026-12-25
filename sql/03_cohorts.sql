-- One row per user per active week. Window trimmed to 13 full Mon-Sun weeks.
WITH base AS (
  SELECT user_pseudo_id, event_name,
    DATE_TRUNC(PARSE_DATE('%Y%m%d', event_date), WEEK(MONDAY)) AS week
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201102' AND '20210131'
),
cohort AS (
  SELECT user_pseudo_id, MIN(week) AS cohort_week
  FROM base
  WHERE event_name = 'first_visit'
  GROUP BY user_pseudo_id
)
SELECT DISTINCT user_pseudo_id, cohort_week, week AS activity_week
FROM base
JOIN cohort USING (user_pseudo_id)
WHERE week >= cohort_week;
