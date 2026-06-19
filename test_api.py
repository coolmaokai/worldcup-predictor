import requests, json

r = requests.get('https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/scoreboard', timeout=10)
data = r.json()
events = data.get('events', [])
print(f'Total events: {len(events)}')
for e in events[:8]:
    name = e.get('name','')
    date = e.get('date','')
    status = e.get('status',{}).get('type',{}).get('description','')
    comps = e.get('competitions', [])
    teams_info = []
    for c in comps:
        for comp in c.get('competitors', []):
            team = comp.get('team',{}).get('displayName','')
            score = comp.get('score','0')
            home_away = comp.get('homeAway','')
            teams_info.append(f'{home_away}:{team}({score})')
    print(f'{date[:16]} | {status} | {" vs ".join(teams_info)}')