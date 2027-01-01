import os, secrets
from datetime import datetime, timezone, timedelta
os.environ.update(SECRET_KEY=secrets.token_hex(32),DATABASE_URL='sqlite+aiosqlite:///:memory:',TELEGRAM_BOT_TOKEN='')
from fastapi.testclient import TestClient
from app.main import app

base='/api/v1/'
def account(c, role):
    email=role+'@example.org'
    password='integration_test'
    response=c.post(base+'auth/signup',json=dict(full_name=role,email=email,password=password,role=role,phone_number='0000000000'))
    assert response.status_code==201,response.text
    token=c.post(base+'auth/login',data=dict(username=email,password=password)).json()['access_token']
    return {'Authorization':'Bearer '+token}

def test_rescue():
    with TestClient(app) as c:
        donor,ngo,volunteer=[account(c,r) for r in ('donor','ngo','volunteer')]
        for headers in (ngo,volunteer):
            assert c.patch(base+'auth/me/location',headers=headers,json=dict(latitude=10,longitude=77)).is_success
        path=base+'ai/basket'
        payload=dict(day='2022-06-01',sold=[120,20,16],stock=100,minimum=10)
        assert c.post(path,json=payload,headers=ngo).status_code==403
        assert c.post(path,json={**payload,'stock':-1},headers=donor).status_code==422
        result=c.post(path,json=payload,headers=donor).json()
        assert result['early']==max(0,100-result['reserve'])
        assert result['standby']+result['early']<=100
        now=datetime.now(timezone.utc)
        data=dict(title='Bread',quantity=5,is_perishable=1,prepared_at=(now-timedelta(hours=2)).isoformat(),
                  expiry_at=(now+timedelta(hours=2)).isoformat(),pickup_lat=10.1,pickup_lng=77.1)
        url=base+'donations/'
        assert c.post(url,json=data,headers=ngo).status_code==403
        assert c.post(url,json={**data,'expiry_at':(now-timedelta(hours=1)).isoformat()},headers=donor).status_code==400
        row=c.post(url,json=data,headers=donor).json()
        link=url+row['id']
        assert c.get(url).status_code==401
        assert "pickup_code" not in c.get(url,headers=ngo).json()[0]
        assert c.get(base+'ai/donations/'+row['id']+'/matches',headers=donor).is_success
        assert c.patch(link+'/claim',headers=volunteer).is_success
        assert not c.patch(link+'/claim',headers=ngo).is_success
        assert c.get(base+'ai/routes/optimize',headers=volunteer).is_success
        assert c.get(url+'my-claims',headers=volunteer).is_success
        def finish(code):
            return c.patch(link+'/complete',headers=volunteer,json=dict(pickup_code=code))
        assert not finish('!').is_success
        assert finish(row['pickup_code']).is_success
        assert not finish(row['pickup_code']).is_success
        assert c.get(base+'ai/impact').json()['total_kg_saved']==5
        assert c.get(base+'ai/leaderboard').is_success

def test_replay():
    import pandas as pd
    from app.routers.basket import model, plan
    d=pd.read_csv('research/daily.csv',parse_dates=['date']).tail(120)
    p=pd.read_csv('research/predictions.csv')
    for i,(_,r) in enumerate(d.iterrows()):
        assert plan(model,r.date,list(r.iloc[1:4]),80,10)['reserve']==p.forest_reserve[i]
