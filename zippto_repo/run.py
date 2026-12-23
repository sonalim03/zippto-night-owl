import duckdb
con=duckdb.connect()
def run(s): return con.execute(s).df()
for s in open('queries.sql').read().split(';\n'):
    if s.strip(): con.execute(s)
Q={
1:"SELECT count(*) n FROM o",
2:"SELECT city, round(sum(gmv-refund),2) net_gmv FROM o WHERE post GROUP BY 1 ORDER BY 2 DESC",
3:"SELECT round(100*avg((band='night')::INT),2) pct FROM o WHERE post",
4:"SELECT band, round(avg(gmv),2) aov FROM o WHERE post GROUP BY 1",
5:"SELECT band, round(100*avg((delivered_minutes<=promised_minutes)::INT),2) ontime FROM o WHERE post GROUP BY 1",
6:"SELECT band, round(avg(revenue-rider-packaging-store_cost),2) cm FROM f WHERE post GROUP BY 1",
7:"SELECT city, round(cm,2) cm FROM city_cm ORDER BY cm",
8:"SELECT round(100*avg((n>=2)::INT),2) pct FROM (SELECT customer_id,count(*) n FROM o WHERE post AND band='night' GROUP BY 1)",
9:"SELECT band, round(100*sum(refund)/sum(gmv),3) rate FROM o WHERE post GROUP BY 1",
10:"SELECT (SELECT count(*) FROM ist)-(SELECT count(*) FROM dedup) n",
11:"SELECT count(*) n FROM raw WHERE created_at LIKE '%Z'",
12:"""WITH u AS (SELECT e.customer_id, e.experiment_group g, count(o.order_id) n FROM 'data/experiment_assignment.csv' e
 LEFT JOIN o ON o.customer_id=e.customer_id AND o.post AND o.band='night' GROUP BY 1,2),
 a AS (SELECT g, avg(n) m, count(*) users FROM u GROUP BY 1)
 SELECT *, round(100*(m/(SELECT m FROM a WHERE g='control')-1),2) lift_pct FROM a ORDER BY g""",
}
if __name__=='__main__':
    for k,q in Q.items(): print('Q',k,run(q).to_dict('records'))
