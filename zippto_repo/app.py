import streamlit as st, pandas as pd
st.set_page_config(page_title="Zippto Night Owl",layout="wide")
@st.cache_data
def load():
    d=pd.read_parquet(__file__.replace('app.py','orders_clean.parquet'))
    d['grp']=d.grp.fillna('unassigned'); d['week']=d.week.astype(str).str[:10]
    d['hour_band']=pd.cut(d.hr,[-1,3,7,11,15,19,23],labels=['00-04 night','04-08','08-12','12-16','16-20','20-24']).astype(str)
    night=d.post & (d.hr<4)
    d.loc[night,'store_cost']=4*56*2300/d[night].groupby('city').city.transform('size')
    d['margin']=d.revenue-d.rider-d.packaging-d.store_cost
    d['ontime']=d.delivered_minutes<=d.promised_minutes
    return d
d=load()
for c,n in [('city','City'),('hour_band','Hour band'),('week','Week'),('grp','Experiment group')]:
    s=st.sidebar.multiselect(n,sorted(d[c].unique()))
    if s: d=d[d[c].isin(s)]
st.title("Zippto Night Owl")
if d.empty: st.info("No orders match these filters."); st.stop()
def kpi(x):
    n=x.groupby('customer_id').size()
    return pd.Series({'Orders':len(x),'GMV':x.gmv.sum(),'AOV':x.gmv.mean(),'Margin/order':x.margin.mean(),'Repeat %':100*(n>=2).mean(),'On-time %':100*x.ontime.mean()})
for col,(k,v) in zip(st.columns(6),kpi(d).items()): col.metric(k,f"{v:,.0f}" if k in('Orders','GMV') else f"{v:,.1f}")
st.caption("Repeat % = customers with 2+ orders within the current filter. Margin excludes refunds; night store cost is shared across each city's night orders.")
level=st.selectbox("Drill down by",['city','store_id','week','hour_band','hr','grp'])
t=pd.DataFrame({k:kpi(g) for k,g in d.groupby(level)}).T
st.bar_chart(t['Margin/order']); st.dataframe(t.round(1),use_container_width=True)
pick=st.selectbox("Show orders for",t.index)
st.dataframe(d[d[level]==pick].head(500))
