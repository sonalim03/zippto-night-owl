import numpy as np
from scipy import stats
from run import run
u=run("""SELECT e.customer_id,e.experiment_group g,
 count(*) FILTER(post AND band='night') night_orders, count(*) FILTER(post AND band='day') day_orders, count(*) FILTER(NOT post) pre_orders,
 coalesce(sum(revenue-rider-packaging) FILTER(post AND band='night'),0) night_margin, coalesce(sum(revenue-rider-packaging) FILTER(post),0) total_margin,
 avg(gmv) FILTER(post AND band='night') night_aov
 FROM 'data/experiment_assignment.csv' e LEFT JOIN o USING(customer_id) GROUP BY 1,2""")
u['conversion']=(u.night_orders>0)*1.0
a,b=u[u.g=='free_delivery'],u[u.g=='control']
print('SRM p',stats.chisquare([len(a),len(b)]).pvalue)
for m in u.columns[2:]:
    x,y=a[m].dropna(),b[m].dropna(); d=x.mean()-y.mean(); h=1.96*np.sqrt(x.var()/len(x)+y.var()/len(y))
    print(f"{m}: free {x.mean():.4f} control {y.mean():.4f} diff {d:.4f} CI [{d-h:.4f}, {d+h:.4f}] p {stats.ttest_ind(x,y,equal_var=False).pvalue:.2g}")
print(run("SELECT week, (count(*) FILTER(grp='free_delivery')/21098.0)/(count(*) FILTER(grp='control')/20902.0)*100-100 AS lift_pct FROM o WHERE post AND band='night' GROUP BY 1 ORDER BY 1"))
