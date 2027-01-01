"""Run python -m research.train at repository root. All splits are chronological."""
from pathlib import Path
import json, joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, confusion_matrix, mean_absolute_error, r2_score
from ai.planner import features

root = Path(__file__).resolve().parent
d = pd.read_csv(root/'daily.csv',parse_dates=['date'])
assert d.date.is_monotonic_increasing and d.date.is_unique and len(d)==600
sold = d.iloc[:,1:4].to_numpy()
items = d.iloc[:,4:].to_numpy()
X = np.array([features(t,s) for t,s in zip(d.date,sold)])
y = items.sum(axis=1)
fit,cal,test = slice(360),slice(360,480),slice(480,None)
truth = y[test]
params = dict(n_estimators=200,min_samples_leaf=5,random_state=42)
forest = RandomForestRegressor(**params).fit(X[fit],y[fit])
boost = GradientBoostingRegressor(loss='huber',max_depth=2,random_state=42).fit(X[fit],y[fit])
def weekday(target):
    return np.array([np.median(target[fit][X[fit,0]==w]) for w in X[:,0]])
def pad(errors):
    return float(np.sort(errors)[int(np.ceil(.95*(len(errors)+1)))-1])
def stats(actual,pred):
    return dict(accuracy=accuracy_score(actual,pred),balanced=balanced_accuracy_score(actual,pred),
                macro_f1=f1_score(actual,pred,average='macro'),matrix=confusion_matrix(actual,pred).tolist())
results={}
audit=pd.DataFrame(dict(day=d.date[test],actual=truth))
for label,target in [('any',y>0),('busy',y>=40)]:
    clf=RandomForestClassifier(**params).fit(X[fit],target[fit])
    predictions=clf.predict(X[test])
    results[label]={'forest':stats(target[test],predictions),
                    'weekday':stats(target[test],weekday(target)[test]>=0.5)}
    audit[label]=predictions
point=forest.predict(X)
for name,p in [('weekday',weekday(y)),('boost',boost.predict(X)),('forest',point)]:
    offset=pad(y[cal]-p[cal])
    bound=np.maximum(0,np.ceil(p[test]+offset))
    audit[name]=p[test]
    audit[name+'_reserve']=bound
    results[name]=dict(mae=mean_absolute_error(truth,p[test]),r2=r2_score(truth,p[test]),
        offset=offset,coverage=float(np.mean(truth<=bound)),mean_reserve=float(bound.mean()),
        misses=int((truth>bound).sum()),active_mae=mean_absolute_error(truth[truth>0],p[test][truth>0]))
# Compare independent item reserves to a flexible basket, at the same nominal level per fitted bound.
separate=np.zeros(len(truth))
combined=np.zeros(len(y))
for col in items.T:
    p=RandomForestRegressor(**params).fit(X[fit],col[fit]).predict(X)
    combined+=p
    separate+=np.maximum(0,np.ceil(p[test]+pad(col[cal]-p[cal])))
audit['sum_reserve']=separate
audit['joint_reserve']=np.ceil(combined[test]+pad(y[cal]-combined[cal]))
for column in ['joint_reserve','sum_reserve']:
    results[column]=dict(coverage=float((truth<=audit[column]).mean()),mean_reserve=float(audit[column].mean()))
results['simulation']={}
for stock in [40,60,80]:
    actual=np.maximum(0,stock-truth)
    table={}
    for name,b in [('point',np.rint(point[test])),('weekday',audit.weekday_reserve),
                   ('sum',separate),('joint',audit.joint_reserve),('boost',audit.boost_reserve),('pool',audit.forest_reserve)]:
        early=np.maximum(0,stock-np.asarray(b))
        offered=early>=10
        table[name]=dict(days=int(offered.sum()),short_days=int(((early>actual)&offered).sum()),
                         pledged=int(early[offered].sum()),covered=int(np.minimum(early,actual)[offered].sum()))
    results['simulation'][stock]=table
# Paired moving-block bootstrap of daily absolute-error differences.
rng=np.random.default_rng(42)
idx=(rng.integers(0,len(truth)-6,(5000,18,1))+np.arange(7)).reshape(5000,-1)[:,:120]
delta=np.abs(truth-point[test])-np.abs(truth-audit.weekday.to_numpy())
results['mae_delta_interval']=np.quantile(delta[idx].mean(axis=1),[.025,.975]).tolist()
results['dates']=[str(d.date.iloc[i].date()) for i in (0,359,360,479,480,599)]
audit.to_csv(root/'predictions.csv',index=False)
(root/'metrics.json').write_text(json.dumps(results,indent=2))
joblib.dump(dict(forest=forest,pad=results['forest']['offset'],max_sales=sold[fit].max(axis=0)),
            root.parent/'ai/models/basket.joblib',compress=3)
print(results)
