-- clean
CREATE TABLE raw AS SELECT * FROM read_csv('data/orders.csv', header=true, types={'created_at':'VARCHAR'});
CREATE TABLE ist AS SELECT * REPLACE (
  CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
   WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram' WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city),
  CASE WHEN created_at LIKE '%Z' THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL 330 MINUTE ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS ts
  FROM raw;
CREATE TABLE dedup AS SELECT * FROM ist QUALIFY row_number() OVER (PARTITION BY order_id,status ORDER BY source_system)=1;
CREATE TABLE clean AS SELECT * FROM dedup WHERE NOT is_test;
CREATE TABLE o AS
 WITH r AS (SELECT regexp_replace(order_id,'-R$','') AS order_id, -sum(gmv) refund FROM clean WHERE status='REFUNDED' GROUP BY 1)
 SELECT c.*, coalesce(r.refund,0) refund, hour(ts) hr, CASE WHEN hour(ts)<4 THEN 'night' ELSE 'day' END band,
  ts>=TIMESTAMP '2026-09-28' AS post, date_trunc('week',ts)::DATE AS week, e.experiment_group grp,
  0.22*(gmv-discount)+delivery_fee AS revenue, k.rider_cost_per_order rider, 7.0 AS packaging
 FROM clean c LEFT JOIN r USING(order_id)
 LEFT JOIN 'data/cost_rider_by_hour.csv' k ON k.hour=hour(c.ts)
 LEFT JOIN 'data/experiment_assignment.csv' e USING(customer_id)
 WHERE status='DELIVERED';
-- night store cost: every night-enabled store x every night since launch
CREATE TABLE store_nights AS SELECT store_id, city, d::DATE AS d, 2300.0 cost
 FROM 'data/stores.csv', range(TIMESTAMP '2026-09-28', (SELECT date_trunc('day',max(ts))+INTERVAL 1 DAY FROM o), INTERVAL 1 DAY) t(d) WHERE night_enabled;
CREATE TABLE f AS SELECT *, CASE WHEN post AND band='night' THEN (SELECT sum(cost) FROM store_nights)/count(*) OVER (PARTITION BY post,band) ELSE 0 END AS store_cost FROM o;
-- city-level allocation of the store cost
CREATE VIEW city_cm AS SELECT city, count(*) orders, (sum(revenue-rider-packaging) - (SELECT sum(cost) FROM store_nights s WHERE s.city=o.city))/count(*) cm
 FROM o WHERE post AND band='night' GROUP BY city;
