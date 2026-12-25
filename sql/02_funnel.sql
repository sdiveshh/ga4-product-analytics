-- Funnel per session: view -> cart -> checkout -> purchase
WITH events AS (
  SELECT
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS session_id,
    event_name,
    event_timestamp,
    device.category AS device,
    traffic_source.medium AS medium
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE event_name IN ('view_item', 'add_to_cart', 'begin_checkout', 'purchase')
),

-- first time each step happened in a session
sessions AS (
  SELECT DISTINCT
    user_pseudo_id,
    session_id,
    device,
    medium,
    MIN(IF(event_name = 'view_item', event_timestamp, NULL)) OVER w AS view_time,
    MIN(IF(event_name = 'add_to_cart', event_timestamp, NULL)) OVER w AS cart_time,
    MIN(IF(event_name = 'begin_checkout', event_timestamp, NULL)) OVER w AS checkout_time,
    MIN(IF(event_name = 'purchase', event_timestamp, NULL)) OVER w AS purchase_time
  FROM events
  WINDOW w AS (PARTITION BY user_pseudo_id, session_id)
)

-- a step counts only if the earlier steps happened before it
SELECT
  device,
  medium,
  COUNTIF(view_time IS NOT NULL) AS viewed,
  COUNTIF(cart_time >= view_time) AS added_to_cart,
  COUNTIF(cart_time >= view_time AND checkout_time >= cart_time) AS began_checkout,
  COUNTIF(cart_time >= view_time AND checkout_time >= cart_time
          AND purchase_time >= checkout_time) AS purchased
FROM sessions
GROUP BY device, medium
ORDER BY viewed DESC;
