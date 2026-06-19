import requests, json

r = requests.get('https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/scoreboard?dates=20260611-20260720', timeout=10)
data = r.json()
events = data.get('events', [])
print(f'Total events: {len(events)}')
for e in events[:20]:
    name = e.get('name','')
    date = e.get('date','')
    status = e.get('status',{}).get('type',{}).get('description','')
    comps = e.get('competitions', [])
    teams_info = []
    venue = ''
    for c in comps:
        venue = c.get('venue',{}).get('fullName','')
        for comp in c.get('competitors', []):
            team = comp.get('team',{}).get('displayName','')
            score = comp.get('score','0')
            home_away = comp.get('homeAway','')
            records = comp.get('records',[{}])
            rec = records[0].get('summary','') if records else ''
            teams_info.append(f'{home_away}:{team}({score}) rec:{rec}')
    print(f'{date[:16]} | {status} | {venue} | {" vs ".join(teams_info)}')