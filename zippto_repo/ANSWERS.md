# Answer table
Tables `o`, `f`, `city_cm` are built in queries.sql.


## Summary
| Q | Question | Answer |
|---|---|---|
| 1 | Delivered orders | 316,981 |
| 2 | Net GMV by city since launch (₹) | Bengaluru 32,123,771.74; Mumbai 29,164,027.49; Gurugram 17,017,372.66; Hyderabad 16,815,852.52 |
| 3 | Night share of orders | 16.89% |
| 4 | AOV night / day | ₹475.08 / ₹575.30 |
| 5 | On-time night / day | 80.31% / 66.58% |
| 6 | Margin per order night / day | −₹21.52 / ₹97.17 |
| 7 | Most negative night city | Hyderabad (−₹52.14) |
| 8 | Night repeat rate | 85.72% |
| 9 | Refund rate night / day | 2.72% / 1.81% |
| 10 | Duplicate rows removed | 3,702 |
| 11 | Raw rows in UTC | 102,224 |
| 12 | Night orders per user, free / control / lift | 0.747 / 0.650 / 14.85% |

Queries for each answer are below.

## Q1
```sql
SELECT count(*) n FROM o
```
|      n |
|-------:|
| 316981 |

## Q2
```sql
SELECT city, round(sum(gmv-refund),2) net_gmv FROM o WHERE post GROUP BY 1 ORDER BY 2 DESC
```
| city      |     net_gmv |
|:----------|------------:|
| Bengaluru | 3.21238e+07 |
| Mumbai    | 2.9164e+07  |
| Gurugram  | 1.70174e+07 |
| Hyderabad | 1.68159e+07 |

## Q3
```sql
SELECT round(100*avg((band='night')::INT),2) pct FROM o WHERE post
```
|   pct |
|------:|
| 16.89 |

## Q4
```sql
SELECT band, round(avg(gmv),2) aov FROM o WHERE post GROUP BY 1
```
| band   |    aov |
|:-------|-------:|
| day    | 575.3  |
| night  | 475.08 |

## Q5
```sql
SELECT band, round(100*avg((delivered_minutes<=promised_minutes)::INT),2) ontime FROM o WHERE post GROUP BY 1
```
| band   |   ontime |
|:-------|---------:|
| day    |    66.58 |
| night  |    80.31 |

## Q6
```sql
SELECT band, round(avg(revenue-rider-packaging-store_cost),2) cm FROM f WHERE post GROUP BY 1
```
| band   |     cm |
|:-------|-------:|
| day    |  97.17 |
| night  | -21.52 |

## Q7
```sql
SELECT city, round(cm,2) cm FROM city_cm ORDER BY cm
```
| city      |     cm |
|:----------|-------:|
| Hyderabad | -52.14 |
| Gurugram  | -50.65 |
| Mumbai    |  -9.41 |
| Bengaluru |  -1.77 |

## Q8
```sql
SELECT round(100*avg((n>=2)::INT),2) pct FROM (SELECT customer_id,count(*) n FROM o WHERE post AND band='night' GROUP BY 1)
```
|   pct |
|------:|
| 85.72 |

## Q9
```sql
SELECT band, round(100*sum(refund)/sum(gmv),3) rate FROM o WHERE post GROUP BY 1
```
| band   |   rate |
|:-------|-------:|
| day    |  1.81  |
| night  |  2.719 |

## Q10
```sql
SELECT (SELECT count(*) FROM ist)-(SELECT count(*) FROM dedup) n
```
|    n |
|-----:|
| 3702 |

## Q11
```sql
SELECT count(*) n FROM raw WHERE created_at LIKE '%Z'
```
|      n |
|-------:|
| 102224 |

## Q12
```sql
WITH u AS (SELECT e.customer_id, e.experiment_group g, count(o.order_id) n FROM 'data/experiment_assignment.csv' e
 LEFT JOIN o ON o.customer_id=e.customer_id AND o.post AND o.band='night' GROUP BY 1,2),
 a AS (SELECT g, avg(n) m, count(*) users FROM u GROUP BY 1)
 SELECT *, round(100*(m/(SELECT m FROM a WHERE g='control')-1),2) lift_pct FROM a ORDER BY g
```
| g             |        m |   users |   lift_pct |
|:--------------|---------:|--------:|-----------:|
| control       | 0.650129 |   20902 |       0    |
| free_delivery | 0.746706 |   21098 |      14.85 |
