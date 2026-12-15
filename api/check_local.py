import hashlib,importlib.util,json,os,sqlite3
from pathlib import Path
from fastapi.testclient import TestClient

root=Path(__file__).resolve().parent
project=root.parent
spec=importlib.util.spec_from_file_location('acc_api',root/'main.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
api.DB_PATH=str(project/'acc.db')
client=TestClient(api.app)
before=hashlib.sha256((project/'acc.db').read_bytes()).hexdigest()
checks=[]
def check(label,condition):
 assert condition,label
 checks.append(label)

teams=client.get('/teams')
check('all 18 ACC teams respond',teams.status_code==200 and len(teams.json())==18)
rows=teams.json()
reference=json.loads((project/'presentation_assets/presentation-numbers.json').read_text())['answers']['q1']
for old in reference:
 row=next(r for r in rows if r['team']==old['team'])
 check(old['team']+' matches Q1',all(row[k]==old[k] for k in ['wins','losses','games_played','efficiency_margin']))
check('all summary rows use December 15',all(r['ratings_date']=='2026-12-15' for r in rows))
virginia=client.get('/teams/virginia')
check('single team has five recent games',virginia.status_code==200 and len(virginia.json()['last_five_games'])==5)
check('Virginia record is 11 and 1',virginia.json()['wins']==11 and virginia.json()['losses']==1)
check('Torvik alias resolves',client.get('/teams/N.C.%20State').status_code==200)
for team in ['NoSuchTeam','Florida',"Virginia' OR 1=1 --"]:
 check('unknown or non ACC team rejected '+team,client.get('/teams/'+team).status_code==404)
for day in ['2026-12-14','2026-11-21','2026-11-02']:
 result=client.get('/games',params={'date':day})
 conn=sqlite3.connect(project/'acc.db')
 count=conn.execute('SELECT COUNT(*) FROM games WHERE game_date=?',(day,)).fetchone()[0];conn.close()
 check('date count agrees '+day,result.status_code==200 and len(result.json())==count)
 check('Eastern dates agree '+day,all(r['game_date']==day for r in result.json()))
check('empty game day returns empty list',client.get('/games',params={'date':'2026-01-01'}).json()==[])
for bad in ['2026-02-30','20261214',"2026-12-14' OR 1=1 --"]:
 check('invalid date rejected '+bad,client.get('/games',params={'date':bad}).status_code==400)
matchup=client.get('/matchup',params={'a':'Virginia','b':'Pittsburgh'})
check('matchup returns ratings',matchup.status_code==200)
check('matchup favorite uses Barthag',matchup.json()['favorite']=='Virginia')
check('matchup gap matches Q1',matchup.json()['efficiency_margin_gap_a_minus_b']==13.42)
check('same team rejected',client.get('/matchup',params={'a':'Virginia','b':'Virginia'}).status_code==400)
check('unrated opponent rejected',client.get('/matchup',params={'a':'Virginia','b':'Adams State'}).status_code==404)
for stat in ['points','rebounds','assists','steals','blocks']:
 result=client.get('/leaders',params={'stat':stat})
 check('leader route responds '+stat,result.status_code==200 and bool(result.json()['players']))
 values=[r['per_game'] for r in result.json()['players']]
 check('leaders sorted '+stat,values==sorted(values,reverse=True))
 unrounded=[r['total']/r['games_played'] for r in result.json()['players']]
 check('leaders use unrounded averages '+stat,unrounded==sorted(unrounded,reverse=True))
 check('leader coverage '+stat,result.json()['coverage']['completed_games']==205)
for stat in ['turnovers','wins',"points); DROP TABLE teams; --"]:
 check('invalid leader stat rejected '+stat,client.get('/leaders',params={'stat':stat}).status_code==400)
check('documentation responds',client.get('/docs').status_code==200)
paths=client.get('/openapi.json').json()['paths']
check('all five required routes documented',all(p in paths for p in ['/teams','/teams/{team}','/games','/matchup','/leaders']))
missing=root/'missing-database-check.db'
api.DB_PATH=str(missing)
check('missing database returns 503',client.get('/teams').status_code==503)
check('missing database is not silently created',not missing.exists())
api.DB_PATH=str(project/'acc.db')
check('API does not change database',hashlib.sha256((project/'acc.db').read_bytes()).hexdigest()==before)
report={'passed':len(checks),'checks':checks,'database_sha256':before}
output=project/'submission_checks'
output.mkdir(exist_ok=True)
(output/'api_local_checks.json').write_text(json.dumps(report,indent=2))
print('API checks passed',len(checks))
