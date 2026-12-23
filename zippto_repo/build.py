from run import *
rows="".join(f"\n## Q{k}\n```sql\n{q}\n```\n{run(q).to_markdown(index=False)}\n" for k,q in Q.items())
open('ANSWERS.md','w').write("# Answer table\nTables `o`, `f`, `city_cm` are built in queries.sql.\n"+rows)
run("SELECT order_id,customer_id,city,store_id,ts,week,hr,band,grp,gmv,refund,revenue,rider,packaging,store_cost,delivered_minutes,promised_minutes,post FROM f").to_parquet('orders_clean.parquet')
