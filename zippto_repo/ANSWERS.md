# Answer table
Tables `o`, `f`, `city_cm` are built in queries.sql.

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
