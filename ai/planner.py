"""Planning units are individual loaves across three approved bread types."""
from datetime import date
import numpy as np

def features(day: date, sold):
    t = day.timetuple().tm_yday * 2*np.pi/365.25
    return [day.weekday(), int(day.weekday()==6), np.sin(t), np.cos(t), *sold, sum(sold)]

def plan(model, day, sold, stock, minimum):
    x = [features(day,sold)]
    estimate = max(0,float(model['forest'].predict(x)[0]))
    reserve = max(0,int(np.ceil(estimate + model['pad'])))
    early = max(0,stock-reserve)
    possible = max(0,stock-round(estimate))
    return dict(reserve=reserve, early=early, standby=max(0,possible-early),
                estimate=round(estimate,1), meets_minimum=early>=minimum,
                outside_training_range=bool(np.any(np.array(sold)>model['max_sales'])))
