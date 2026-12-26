import pandas as pd, numpy as np
d=pd.read_parquet(__file__.replace('forecast.py','orders_clean.parquet'))
n=d[d.post&(d.band=='night')]
s=n.groupby(pd.to_datetime(n.ts).dt.normalize()).size()
def fc(train,days):   # level = last 28 days average, shaped by weekday
    idx=train.groupby(train.index.dayofweek).mean()/train.mean()
    return pd.Series(train.iloc[-28:].mean()*idx.loc[days.dayofweek].values,index=days)
test=s.iloc[-14:]; p=fc(s.iloc[:-14],test.index)
err=(np.abs(p-test)/test).mean()*100
f=fc(s,pd.date_range(s.index[-1]+pd.Timedelta(days=1),periods=28))
res=(s-fc(s,s.index)).iloc[-28:].std()
print('backtest MAPE %.1f, daily band +-%.0f'%(err,1.96*res))
print(pd.DataFrame({'week_start':f.index[::7].date,'night_orders':f.values.reshape(4,7).sum(1).round()}))
print('actual weekly',s.resample('W').sum().tolist())
