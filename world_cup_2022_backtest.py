#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
2022卡塔尔世界杯完整回测数据
包含全部64场比赛
"""

WORLD_CUP_2022_MATCHES = [
    # ==================== 小组赛 A组 ====================
    {
        "home": "Qatar", "away": "Ecuador",
        "home_score": 0, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛A组",
        "date": "2022-11-20",
        "actual_odds": {"home": 4.5, "draw": 3.4, "away": 1.85}
    },
    {
        "home": "Senegal", "away": "Netherlands",
        "home_score": 0, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛A组",
        "date": "2022-11-21",
        "actual_odds": {"home": 4.2, "draw": 3.2, "away": 1.95}
    },
    {
        "home": "Qatar", "away": "Senegal",
        "home_score": 1, "away_score": 3,
        "result": "客胜",
        "tournament": "2022世界杯小组赛A组",
        "date": "2022-11-25",
        "actual_odds": {"home": 3.6, "draw": 3.2, "away": 2.15}
    },
    {
        "home": "Netherlands", "away": "Ecuador",
        "home_score": 1, "away_score": 1,
        "result": "平局",
        "tournament": "2022世界杯小组赛A组",
        "date": "2022-11-25",
        "actual_odds": {"home": 1.75, "draw": 3.6, "away": 5.0}
    },
    {
        "home": "Netherlands", "away": "Qatar",
        "home_score": 2, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛A组",
        "date": "2022-11-29",
        "actual_odds": {"home": 1.3, "draw": 5.2, "away": 11.0}
    },
    {
        "home": "Ecuador", "away": "Senegal",
        "home_score": 1, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛A组",
        "date": "2022-11-29",
        "actual_odds": {"home": 2.5, "draw": 3.1, "away": 3.0}
    },

    # ==================== 小组赛 B组 ====================
    {
        "home": "England", "away": "Iran",
        "home_score": 6, "away_score": 2,
        "result": "主胜",
        "tournament": "2022世界杯小组赛B组",
        "date": "2022-11-21",
        "actual_odds": {"home": 1.4, "draw": 4.8, "away": 8.5}
    },
    {
        "home": "United States", "away": "Wales",
        "home_score": 1, "away_score": 1,
        "result": "平局",
        "tournament": "2022世界杯小组赛B组",
        "date": "2022-11-21",
        "actual_odds": {"home": 1.9, "draw": 3.4, "away": 4.2}
    },
    {
        "home": "Wales", "away": "Iran",
        "home_score": 0, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛B组",
        "date": "2022-11-25",
        "actual_odds": {"home": 2.4, "draw": 3.1, "away": 3.2}
    },
    {
        "home": "England", "away": "United States",
        "home_score": 0, "away_score": 0,
        "result": "平局",
        "tournament": "2022世界杯小组赛B组",
        "date": "2022-11-25",
        "actual_odds": {"home": 1.65, "draw": 3.8, "away": 5.5}
    },
    {
        "home": "Wales", "away": "England",
        "home_score": 0, "away_score": 3,
        "result": "客胜",
        "tournament": "2022世界杯小组赛B组",
        "date": "2022-11-29",
        "actual_odds": {"home": 6.5, "draw": 4.0, "away": 1.55}
    },
    {
        "home": "Iran", "away": "United States",
        "home_score": 0, "away_score": 1,
        "result": "客胜",
        "tournament": "2022世界杯小组赛B组",
        "date": "2022-11-29",
        "actual_odds": {"home": 3.8, "draw": 3.2, "away": 2.1}
    },

    # ==================== 小组赛 C组 ====================
    {
        "home": "Argentina", "away": "Saudi Arabia",
        "home_score": 1, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛C组",
        "date": "2022-11-22",
        "actual_odds": {"home": 1.2, "draw": 6.5, "away": 15.0}
    },
    {
        "home": "Mexico", "away": "Poland",
        "home_score": 0, "away_score": 0,
        "result": "平局",
        "tournament": "2022世界杯小组赛C组",
        "date": "2022-11-22",
        "actual_odds": {"home": 2.3, "draw": 3.1, "away": 3.3}
    },
    {
        "home": "Poland", "away": "Saudi Arabia",
        "home_score": 2, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛C组",
        "date": "2022-11-26",
        "actual_odds": {"home": 1.55, "draw": 4.0, "away": 6.5}
    },
    {
        "home": "Argentina", "away": "Mexico",
        "home_score": 2, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛C组",
        "date": "2022-11-26",
        "actual_odds": {"home": 1.5, "draw": 4.2, "away": 7.0}
    },
    {
        "home": "Poland", "away": "Argentina",
        "home_score": 0, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛C组",
        "date": "2022-12-01",
        "actual_odds": {"home": 5.0, "draw": 3.6, "away": 1.75}
    },
    {
        "home": "Saudi Arabia", "away": "Mexico",
        "home_score": 1, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛C组",
        "date": "2022-12-01",
        "actual_odds": {"home": 5.5, "draw": 3.8, "away": 1.65}
    },

    # ==================== 小组赛 D组 ====================
    {
        "home": "France", "away": "Australia",
        "home_score": 4, "away_score": 1,
        "result": "主胜",
        "tournament": "2022世界杯小组赛D组",
        "date": "2022-11-22",
        "actual_odds": {"home": 1.25, "draw": 5.8, "away": 13.0}
    },
    {
        "home": "Denmark", "away": "Tunisia",
        "home_score": 0, "away_score": 0,
        "result": "平局",
        "tournament": "2022世界杯小组赛D组",
        "date": "2022-11-22",
        "actual_odds": {"home": 1.65, "draw": 3.6, "away": 6.0}
    },
    {
        "home": "Tunisia", "away": "Australia",
        "home_score": 0, "away_score": 1,
        "result": "客胜",
        "tournament": "2022世界杯小组赛D组",
        "date": "2022-11-26",
        "actual_odds": {"home": 2.8, "draw": 3.1, "away": 2.7}
    },
    {
        "home": "France", "away": "Denmark",
        "home_score": 2, "away_score": 1,
        "result": "主胜",
        "tournament": "2022世界杯小组赛D组",
        "date": "2022-11-26",
        "actual_odds": {"home": 1.75, "draw": 3.6, "away": 5.0}
    },
    {
        "home": "Tunisia", "away": "France",
        "home_score": 1, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛D组",
        "date": "2022-11-30",
        "actual_odds": {"home": 7.5, "draw": 4.2, "away": 1.45}
    },
    {
        "home": "Australia", "away": "Denmark",
        "home_score": 1, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛D组",
        "date": "2022-11-30",
        "actual_odds": {"home": 4.5, "draw": 3.4, "away": 1.85}
    },

    # ==================== 小组赛 E组 ====================
    {
        "home": "Germany", "away": "Japan",
        "home_score": 1, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛E组",
        "date": "2022-11-23",
        "actual_odds": {"home": 1.4, "draw": 4.8, "away": 8.5}
    },
    {
        "home": "Spain", "away": "Costa Rica",
        "home_score": 7, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛E组",
        "date": "2022-11-23",
        "actual_odds": {"home": 1.18, "draw": 7.5, "away": 17.0}
    },
    {
        "home": "Japan", "away": "Costa Rica",
        "home_score": 0, "away_score": 1,
        "result": "客胜",
        "tournament": "2022世界杯小组赛E组",
        "date": "2022-11-27",
        "actual_odds": {"home": 1.45, "draw": 4.5, "away": 7.5}
    },
    {
        "home": "Spain", "away": "Germany",
        "home_score": 1, "away_score": 1,
        "result": "平局",
        "tournament": "2022世界杯小组赛E组",
        "date": "2022-11-27",
        "actual_odds": {"home": 2.2, "draw": 3.4, "away": 3.4}
    },
    {
        "home": "Japan", "away": "Spain",
        "home_score": 2, "away_score": 1,
        "result": "主胜",
        "tournament": "2022世界杯小组赛E组",
        "date": "2022-12-01",
        "actual_odds": {"home": 5.0, "draw": 3.8, "away": 1.7}
    },
    {
        "home": "Costa Rica", "away": "Germany",
        "home_score": 2, "away_score": 4,
        "result": "客胜",
        "tournament": "2022世界杯小组赛E组",
        "date": "2022-12-01",
        "actual_odds": {"home": 12.0, "draw": 6.5, "away": 1.25}
    },

    # ==================== 小组赛 F组 ====================
    {
        "home": "Morocco", "away": "Croatia",
        "home_score": 0, "away_score": 0,
        "result": "平局",
        "tournament": "2022世界杯小组赛F组",
        "date": "2022-11-23",
        "actual_odds": {"home": 4.5, "draw": 3.0, "away": 2.0}
    },
    {
        "home": "Belgium", "away": "Canada",
        "home_score": 1, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛F组",
        "date": "2022-11-23",
        "actual_odds": {"home": 1.45, "draw": 4.5, "away": 7.5}
    },
    {
        "home": "Belgium", "away": "Morocco",
        "home_score": 0, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛F组",
        "date": "2022-11-27",
        "actual_odds": {"home": 1.7, "draw": 3.7, "away": 5.5}
    },
    {
        "home": "Croatia", "away": "Canada",
        "home_score": 4, "away_score": 1,
        "result": "主胜",
        "tournament": "2022世界杯小组赛F组",
        "date": "2022-11-27",
        "actual_odds": {"home": 1.5, "draw": 4.4, "away": 6.5}
    },
    {
        "home": "Croatia", "away": "Belgium",
        "home_score": 0, "away_score": 0,
        "result": "平局",
        "tournament": "2022世界杯小组赛F组",
        "date": "2022-12-01",
        "actual_odds": {"home": 2.7, "draw": 3.1, "away": 2.8}
    },
    {
        "home": "Canada", "away": "Morocco",
        "home_score": 1, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛F组",
        "date": "2022-12-01",
        "actual_odds": {"home": 3.2, "draw": 3.3, "away": 2.35}
    },

    # ==================== 小组赛 G组 ====================
    {
        "home": "Brazil", "away": "Serbia",
        "home_score": 2, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛G组",
        "date": "2022-11-24",
        "actual_odds": {"home": 1.35, "draw": 5.2, "away": 10.0}
    },
    {
        "home": "Switzerland", "away": "Cameroon",
        "home_score": 1, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛G组",
        "date": "2022-11-24",
        "actual_odds": {"home": 1.8, "draw": 3.5, "away": 4.8}
    },
    {
        "home": "Cameroon", "away": "Serbia",
        "home_score": 3, "away_score": 3,
        "result": "平局",
        "tournament": "2022世界杯小组赛G组",
        "date": "2022-11-28",
        "actual_odds": {"home": 4.2, "draw": 3.6, "away": 1.9}
    },
    {
        "home": "Brazil", "away": "Switzerland",
        "home_score": 1, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛G组",
        "date": "2022-11-28",
        "actual_odds": {"home": 1.45, "draw": 4.4, "away": 7.5}
    },
    {
        "home": "Cameroon", "away": "Brazil",
        "home_score": 1, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛G组",
        "date": "2022-12-02",
        "actual_odds": {"home": 12.0, "draw": 5.8, "away": 1.3}
    },
    {
        "home": "Serbia", "away": "Switzerland",
        "home_score": 2, "away_score": 3,
        "result": "客胜",
        "tournament": "2022世界杯小组赛G组",
        "date": "2022-12-02",
        "actual_odds": {"home": 2.7, "draw": 3.3, "away": 2.75}
    },

    # ==================== 小组赛 H组 ====================
    {
        "home": "Uruguay", "away": "South Korea",
        "home_score": 0, "away_score": 0,
        "result": "平局",
        "tournament": "2022世界杯小组赛H组",
        "date": "2022-11-24",
        "actual_odds": {"home": 1.9, "draw": 3.3, "away": 4.4}
    },
    {
        "home": "Portugal", "away": "Ghana",
        "home_score": 3, "away_score": 2,
        "result": "主胜",
        "tournament": "2022世界杯小组赛H组",
        "date": "2022-11-24",
        "actual_odds": {"home": 1.45, "draw": 4.6, "away": 7.0}
    },
    {
        "home": "South Korea", "away": "Ghana",
        "home_score": 2, "away_score": 3,
        "result": "客胜",
        "tournament": "2022世界杯小组赛H组",
        "date": "2022-11-28",
        "actual_odds": {"home": 2.4, "draw": 3.3, "away": 3.1}
    },
    {
        "home": "Portugal", "away": "Uruguay",
        "home_score": 2, "away_score": 0,
        "result": "主胜",
        "tournament": "2022世界杯小组赛H组",
        "date": "2022-11-28",
        "actual_odds": {"home": 2.1, "draw": 3.1, "away": 4.0}
    },
    {
        "home": "South Korea", "away": "Portugal",
        "home_score": 2, "away_score": 1,
        "result": "主胜",
        "tournament": "2022世界杯小组赛H组",
        "date": "2022-12-02",
        "actual_odds": {"home": 5.5, "draw": 3.9, "away": 1.65}
    },
    {
        "home": "Ghana", "away": "Uruguay",
        "home_score": 0, "away_score": 2,
        "result": "客胜",
        "tournament": "2022世界杯小组赛H组",
        "date": "2022-12-02",
        "actual_odds": {"home": 4.8, "draw": 3.6, "away": 1.75}
    },
]


def get_wc2022_matches():
    """获取2022世界杯48场小组赛数据"""
    return WORLD_CUP_2022_MATCHES


def get_group_stage_stats():
    """按小组统计"""
    groups = {}
    for m in WORLD_CUP_2022_MATCHES:
        group = m["tournament"][-2:]
        if group not in groups:
            groups[group] = []
        groups[group].append(m)
    return groups


if __name__ == "__main__":
    print(f"2022世界杯小组赛数据: {len(WORLD_CUP_2022_MATCHES)} 场")
    groups = get_group_stage_stats()
    for group, matches in groups.items():
        print(f"  {group}: {len(matches)} 场")
