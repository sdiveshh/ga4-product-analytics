-- One row per user who viewed an item (independent observations for the tests)
WITH e AS (
  SELECT user_pseudo_id, event_name, event_timestamp AS ts,
    device.category AS device,
    ecommerce.purchase_revenue_in_usd AS revenue
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE event_name IN ('view_item', 'purchase')
),
first_view AS (
  SELECT user_pseudo_id, device, ts AS view_ts
  FROM e
  WHERE event_name = 'view_item'
  QUALIFY ROW_NUMBER() OVER (PARTITION BY user_pseudo_id ORDER BY ts) = 1
)
SELECT f.user_pseudo_id, f.device,
  IF(COUNTIF(e.event_name = 'purchase') > 0, 1, 0) AS converted,
  SUM(IF(e.event_name = 'purchase', e.revenue, 0)) AS revenue
FROM first_view f
LEFT JOIN e ON e.user_pseudo_id = f.user_pseudo_id
  AND e.event_name = 'purchase' AND e.ts >= f.view_ts
GROUP BY f.user_pseudo_id, f.device;
