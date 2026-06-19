#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""列出所有比赛 - UTF-8输出"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, '.')
from football_data import FootballDataFetcher, TEAM_CN_NAME

fetcher = FootballDataFetcher()
matches = fetcher.get_world_cup_matches()

print('=== All finished matches (with cn names) ===')
for m in matches:
    if m.get('status') == 'Full Time':
        h = TEAM_CN_NAME.get(m['home_team'], m['home_team'])
        a = TEAM_CN_NAME.get(m['away_team'], m['away_team'])
        print(f"  {h} {m['home_score']}-{m['away_score']} {a}  [{m['match_time'][:10]}]")

print()
print('=== Today June 17 matches ===')
for m in matches:
    if '2026-06-17' in m.get('match_time', ''):
        h = TEAM_CN_NAME.get(m['home_team'], m['home_team'])
        a = TEAM_CN_NAME.get(m['away_team'], m['away_team'])
        print(f"  {h} vs {a} - {m['status']}")
        if m.get('status') == 'Full Time':
            print(f"    Score: {m['home_score']}-{m['away_score']}")

print()
print('=== Total stats ===')
finished = [m for m in matches if m.get('status') == 'Full Time']
scheduled = [m for m in matches if m.get('status') == 'Scheduled']
in_progress = [m for m in matches if m.get('status') not in ['Full Time', 'Scheduled']]
print(f'Total: {len(matches)}')
print(f'Finished: {len(finished)}')
print(f'Scheduled: {len(scheduled)}')
print(f'In progress/other: {len(in_progress)}')
