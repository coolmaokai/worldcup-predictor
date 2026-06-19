#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""测试ESPN真实裁判数据"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, '.')
from football_data import FootballDataFetcher, TEAM_CN_NAME, REFEREE_DB

print("正在调用ESPN API获取真实裁判数据... (约30秒)")
fetcher = FootballDataFetcher()
matches = fetcher.get_world_cup_matches()

print(f"\n=== 前30场比赛真实裁判 ===\n")
for m in matches[:30]:
    h = TEAM_CN_NAME.get(m['home_team'], m['home_team'])
    a = TEAM_CN_NAME.get(m['away_team'], m['away_team'])
    rid = m.get('referee_id', '')
    if rid:
        ref = REFEREE_DB.get(rid, {})
        rname = ref.get('name', '未知')
        rcountry = ref.get('country_cn', '')
        print(f"  {h} vs {a}  =>  {rname} ({rcountry})  [ID: {rid}]")
    else:
        print(f"  {h} vs {a}  =>  未知裁判")
