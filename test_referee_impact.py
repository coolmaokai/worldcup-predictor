#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试裁判因素对比赛预测的影响
"""

import sys
sys.path.insert(0, '.')

from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher, TEAM_DB
from referee_factor import WC2026_REFEREES, calculate_referee_impact


def test_referee_impact():
    """测试裁判对关键比赛的影响"""
    print("=" * 70)
    print("2026世界杯 - 裁判因素对关键比赛的影响分析")
    print("=" * 70)

    fetcher = FootballDataFetcher()
    analyzer = ScoreAnalyzer()

    test_cases = [
        # (主队, 客队, 裁判ID, 描述)
        ("United States", "Mexico", "REF_NA_001", "东道主德比：美国vs墨西哥 (美国裁判埃尔法思)"),
        ("United States", "Mexico", "REF_NA_002", "东道主德比：美国vs墨西哥 (墨西哥裁判拉莫斯)"),
        ("Mexico", "United States", "REF_NA_001", "东道主德比：墨西哥vs美国 (美国裁判)"),
        ("Argentina", "Brazil", "REF_SA_001", "南美德比：阿根廷vs巴西 (巴西裁判克劳斯)"),
        ("Brazil", "Argentina", "REF_SA_002", "南美德比：巴西vs阿根廷 (阿根廷裁判皮塔纳)"),
        ("England", "Iran", "REF_NA_001", "政治对决：英格兰vs伊朗 (美国裁判)"),
        ("Japan", "South Korea", "REF_AS_002", "东亚德比：日本vs韩国 (中国裁判马宁)"),
        ("France", "Morocco", "REF_AF_001", "非欧对决：法国vs摩洛哥 (非洲裁判戈麦斯)"),
        ("Netherlands", "Argentina", "REF_EUR_001", "焦点战：荷兰vs阿根廷 (英格兰裁判泰勒)"),
        ("Portugal", "Uruguay", "REF_SA_003", "葡乌对决：葡萄牙vs乌拉圭 (巴西裁判桑帕约)"),
    ]

    for home, away, ref_id, desc in test_cases:
        print(f"\n{'=' * 70}")
        print(f"对阵: {home} vs {away}")
        print(f"描述: {desc}")
        print(f"裁判: {WC2026_REFEREES[ref_id]['name']} ({WC2026_REFEREES[ref_id]['country']})")
        print(f"执法风格: {WC2026_REFEREES[ref_id]['style']}  "
              f"严格度:{WC2026_REFEREES[ref_id]['strictness']}")
        print(f"-" * 70)

        hd = fetcher.get_team_details(home)
        ad = fetcher.get_team_details(away)
        h2h = fetcher.get_head_to_head(home, away)
        weather = {"temperature": 25, "humidity": 60, "weather": "晴朗"}
        odds = fetcher.get_odds("", home, away)
        venue_city = "洛杉矶"

        # 不考虑裁判因素
        result_no_ref = analyzer.comprehensive_score(hd, ad, h2h, weather, odds, venue_city, None)

        # 考虑裁判因素
        result_with_ref = analyzer.comprehensive_score(hd, ad, h2h, weather, odds, venue_city, ref_id)

        # 对比分析
        print(f"无裁判因素: {home} 胜率 {result_no_ref['home_pct']}%  "
              f"平局 {result_no_ref['draw_pct']}%  "
              f"{away} 胜率 {result_no_ref['away_pct']}%")
        print(f"    预测结果: {result_no_ref['prediction']}  "
              f"综合得分 {result_no_ref['home_total']:.2f} vs {result_no_ref['away_total']:.2f}")

        print()
        print(f"有裁判因素: {home} 胜率 {result_with_ref['home_pct']}%  "
              f"平局 {result_with_ref['draw_pct']}%  "
              f"{away} 胜率 {result_with_ref['away_pct']}%")
        print(f"    预测结果: {result_with_ref['prediction']}  "
              f"综合得分 {result_with_ref['home_total']:.2f} vs {result_with_ref['away_total']:.2f}")

        print()
        print(f"裁判影响详情: {result_with_ref['referee_impact']}")

        # 计算胜率变化
        h_change = result_with_ref['home_pct'] - result_no_ref['home_pct']
        a_change = result_with_ref['away_pct'] - result_no_ref['away_pct']
        print(f"胜率变化: {home} {h_change:+.1f}%, {away} {a_change:+.1f}%")

        # 如果预测结果改变，特别标注
        if result_with_ref['prediction'] != result_no_ref['prediction']:
            print(f"  ⚠️  裁判因素改变了预测结果: {result_no_ref['prediction']} → {result_with_ref['prediction']}")


def analyze_referee_biases():
    """分析各裁判的偏好倾向"""
    print("\n\n" + "=" * 70)
    print("2026世界杯裁判执法倾向分析")
    print("=" * 70)

    for ref_id, ref in WC2026_REFEREES.items():
        print(f"\n[{ref['confederation']}] {ref['name']} ({ref['country']})")
        print(f"  风格: {ref['style']}  严格度: {ref['strictness']}  "
              f"场均黄牌: {ref['card_avg']:.1f}  点球率: {ref['penalty_rate']:.2f}")

        if ref.get("is_host_nation_ref"):
            print(f"  ⭐ 东道主裁判，执法美国/墨西哥/加拿大比赛时主队受益显著")

        if ref["favor_nations"]:
            print(f"  ✓ 偏好国家: {', '.join(ref['favor_nations'])}")
        if ref["conflict_nations"]:
            print(f"  ✗ 冲突国家: {', '.join(ref['conflict_nations'])}")

        # 大洲偏好
        if ref["same_continent_bonus"]:
            bonuses = [f"{k}:+{v:.2f}" for k, v in ref["same_continent_bonus"].items()]
            print(f"  同大洲加成: {', '.join(bonuses)}")
        if ref.get("continent_bias"):
            biases = [f"{k}:{v:+.2f}" for k, v in ref["continent_bias"].items()]
            print(f"  大洲偏见: {', '.join(biases)}")


if __name__ == "__main__":
    test_referee_impact()
    analyze_referee_biases()
