#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试比赛数据"""
import sys
sys.path.insert(0, '.')
from football_data import FootballDataFetcher

fetcher = FootballDataFetcher()
matches = fetcher.get_world_cup_matches()
print(f'Total matches: {len(matches)}')
finished = [m for m in matches if m.get('status') == 'Full Time']
scheduled = [m for m in matches if m.get('status') == 'Scheduled']
print(f'Finished: {len(finished)}')
print(f'Scheduled: {len(scheduled)}')
print()
print('Sample finished matches:')
for m in finished[:5]:
    print(f"  {m['home_team']} {m['home_score']}-{m['away_score']} {m['away_team']}  [{m['city']}]")
print()
print('Today match Austria vs Jordan:')
for m in matches:
    if m['home_team'] == 'Austria':
        print(f"  {m['home_team']} vs {m['away_team']}")
        print(f"  Time: {m['match_time']}")
        print(f"  Status: {m['status']}")
        print(f"  Referee ID: {m['referee_id']}")
        print(f"  Venue: {m['venue']} ({m['city']})")
