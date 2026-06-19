#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
裁判因素分析模块
基于裁判国籍、大洲、执法风格等客观因素计算对比赛的影响
"""
from i18n import t

# 2026世界杯完整裁判数据库
WC2026_REFEREES = {
    # ===== 欧洲裁判 =====
    "REF_EUR_001": {
        "name": "安东尼·泰勒", "name_en": "Anthony Taylor",
        "country": "England", "continent": "europe", "confederation": "UEFA",
        "strictness": 7.5, "card_avg": 4.2, "penalty_rate": 0.28, "var_overturn": 0.12,
        "style": "严格",
        "same_continent_bonus": {"europe": 0.15},  # 对欧洲球队更熟悉，轻微利好
        "continent_bias": {"south_america": -0.10, "asia": 0.05},  # 对南美球队略严，亚洲球队略松
        "conflict_nations": ["Argentina"],
        "favor_nations": ["Germany", "Netherlands", "England", "France"],
        "major_tournaments": 12,
        "wc_experience": 4,
    },
    "REF_EUR_002": {
        "name": "达尼埃莱·奥萨托", "name_en": "Daniele Orsato",
        "country": "Italy", "continent": "europe", "confederation": "UEFA",
        "strictness": 8.0, "card_avg": 5.1, "penalty_rate": 0.32, "var_overturn": 0.15,
        "style": "极严格",
        "same_continent_bonus": {"europe": 0.10},
        "continent_bias": {"south_america": 0.05, "africa": -0.05},
        "conflict_nations": [],
        "favor_nations": ["France", "Spain", "Italy"],
        "major_tournaments": 15,
        "wc_experience": 6,
    },
    "REF_EUR_003": {
        "name": "克莱门特·蒂尔潘", "name_en": "Clément Turpin",
        "country": "France", "continent": "europe", "confederation": "UEFA",
        "strictness": 6.5, "card_avg": 3.8, "penalty_rate": 0.25, "var_overturn": 0.10,
        "style": "适中偏松",
        "same_continent_bonus": {"europe": 0.12},
        "continent_bias": {"south_america": 0.08, "north_america": -0.05},
        "conflict_nations": [],
        "favor_nations": ["Brazil", "Portugal", "France"],
        "major_tournaments": 11,
        "wc_experience": 4,
    },
    "REF_EUR_004": {
        "name": "丹尼尔·西伯特", "name_en": "Daniel Siebert",
        "country": "Germany", "continent": "europe", "confederation": "UEFA",
        "strictness": 7.2, "card_avg": 4.5, "penalty_rate": 0.27, "var_overturn": 0.11,
        "style": "严格",
        "same_continent_bonus": {"europe": 0.10},
        "continent_bias": {"asia": 0.05, "africa": -0.05},
        "conflict_nations": [],
        "favor_nations": ["Germany", "Netherlands"],
        "major_tournaments": 8,
        "wc_experience": 2,
    },
    "REF_EUR_005": {
        "name": "斯拉夫科·温契奇", "name_en": "Slavko Vincic",
        "country": "Slovenia", "continent": "europe", "confederation": "UEFA",
        "strictness": 6.8, "card_avg": 4.0, "penalty_rate": 0.26, "var_overturn": 0.10,
        "style": "适中",
        "same_continent_bonus": {"europe": 0.08},
        "continent_bias": {},
        "conflict_nations": [],
        "favor_nations": [],
        "major_tournaments": 7,
        "wc_experience": 3,
    },

    # ===== 南美裁判 =====
    "REF_SA_001": {
        "name": "拉斐尔·克劳斯", "name_en": "Raphael Claus",
        "country": "Brazil", "continent": "south_america", "confederation": "CONMEBOL",
        "strictness": 5.5, "card_avg": 3.2, "penalty_rate": 0.22, "var_overturn": 0.08,
        "style": "宽松",
        "same_continent_bonus": {"south_america": 0.18},  # 南美裁判对南美球队明显有利
        "continent_bias": {"europe": -0.12, "north_america": 0.05},
        "conflict_nations": ["Argentina"],  # 巴阿对立
        "favor_nations": ["Brazil", "Uruguay", "Colombia"],
        "major_tournaments": 9,
        "wc_experience": 3,
    },
    "REF_SA_002": {
        "name": "内斯托尔·皮塔纳", "name_en": "Nestor Pitana",
        "country": "Argentina", "continent": "south_america", "confederation": "CONMEBOL",
        "strictness": 6.0, "card_avg": 3.5, "penalty_rate": 0.24, "var_overturn": 0.09,
        "style": "适中偏松",
        "same_continent_bonus": {"south_america": 0.15},
        "continent_bias": {"europe": -0.08},
        "conflict_nations": ["Brazil", "England"],
        "favor_nations": ["Argentina", "Uruguay"],
        "major_tournaments": 12,
        "wc_experience": 5,
    },
    "REF_SA_003": {
        "name": "威尔顿·桑帕约", "name_en": "Wilton Sampaio",
        "country": "Brazil", "continent": "south_america", "confederation": "CONMEBOL",
        "strictness": 5.8, "card_avg": 3.4, "penalty_rate": 0.23, "var_overturn": 0.08,
        "style": "宽松",
        "same_continent_bonus": {"south_america": 0.16},
        "continent_bias": {"europe": -0.10},
        "conflict_nations": ["Argentina"],
        "favor_nations": ["Brazil"],
        "major_tournaments": 8,
        "wc_experience": 2,
    },

    # ===== 中北美裁判 =====
    "REF_NA_001": {
        "name": "伊斯梅尔·埃尔法思", "name_en": "Ismail Elfath",
        "country": "United States", "continent": "north_america", "confederation": "CONCACAF",
        "strictness": 6.0, "card_avg": 3.5, "penalty_rate": 0.26, "var_overturn": 0.11,
        "style": "适中偏松",
        "same_continent_bonus": {"north_america": 0.20},  # 东道主裁判对主队更友好
        "continent_bias": {"asia": 0.05, "africa": 0.05},
        "conflict_nations": ["Iran"],  # 美伊对立
        "favor_nations": ["United States", "Mexico", "Canada", "Morocco"],
        "major_tournaments": 6,
        "wc_experience": 2,
        "is_host_nation_ref": True,
    },
    "REF_NA_002": {
        "name": "塞萨尔·拉莫斯", "name_en": "Cesar Ramos",
        "country": "Mexico", "continent": "north_america", "confederation": "CONCACAF",
        "strictness": 7.5, "card_avg": 4.6, "penalty_rate": 0.29, "var_overturn": 0.14,
        "style": "严格",
        "same_continent_bonus": {"north_america": 0.18},
        "continent_bias": {"south_america": 0.08},
        "conflict_nations": ["United States"],  # 墨美对立
        "favor_nations": ["Mexico", "Colombia", "Ecuador"],
        "major_tournaments": 7,
        "wc_experience": 3,
        "is_host_nation_ref": True,
    },
    "REF_NA_003": {
        "name": "乔瓦尼·巴夏诺", "name_en": "Giovanni Battista",
        "country": "Canada", "continent": "north_america", "confederation": "CONCACAF",
        "strictness": 6.2, "card_avg": 3.8, "penalty_rate": 0.25, "var_overturn": 0.10,
        "style": "适中",
        "same_continent_bonus": {"north_america": 0.15},
        "continent_bias": {},
        "conflict_nations": [],
        "favor_nations": ["Canada", "United States", "Mexico"],
        "major_tournaments": 4,
        "wc_experience": 1,
        "is_host_nation_ref": True,
    },

    # ===== 亚洲裁判 =====
    "REF_AS_001": {
        "name": "穆罕默德·阿卜杜拉·哈桑", "name_en": "Mohammed Abdulla Hassan",
        "country": "United Arab Emirates", "continent": "asia", "confederation": "AFC",
        "strictness": 7.0, "card_avg": 4.5, "penalty_rate": 0.27, "var_overturn": 0.13,
        "style": "适中偏严",
        "same_continent_bonus": {"asia": 0.15},  # 亚洲裁判对亚洲球队更有利
        "continent_bias": {"africa": 0.05, "europe": -0.08},
        "conflict_nations": [],
        "favor_nations": ["Saudi Arabia", "Qatar", "Iran", "Japan", "South Korea"],
        "major_tournaments": 5,
        "wc_experience": 2,
    },
    "REF_AS_002": {
        "name": "马宁", "name_en": "Ma Ning",
        "country": "China", "continent": "asia", "confederation": "AFC",
        "strictness": 8.5, "card_avg": 5.5, "penalty_rate": 0.35, "var_overturn": 0.18,
        "style": "极严格",
        "same_continent_bonus": {"asia": 0.12},
        "continent_bias": {"europe": -0.05},
        "conflict_nations": ["Japan", "South Korea"],  # 东亚竞争
        "favor_nations": ["China", "Australia"],
        "major_tournaments": 3,
        "wc_experience": 1,
    },
    "REF_AS_003": {
        "name": "尤苏夫·马阿德", "name_en": "Yousef Al-Marzouq",
        "country": "Kuwait", "continent": "asia", "confederation": "AFC",
        "strictness": 7.2, "card_avg": 4.3, "penalty_rate": 0.28, "var_overturn": 0.12,
        "style": "严格",
        "same_continent_bonus": {"asia": 0.14},
        "continent_bias": {},
        "conflict_nations": [],
        "favor_nations": ["Saudi Arabia", "Qatar", "Kuwait"],
        "major_tournaments": 4,
        "wc_experience": 1,
    },

    # ===== 非洲裁判 =====
    "REF_AF_001": {
        "name": "维克托·戈麦斯", "name_en": "Victor Gomes",
        "country": "South Africa", "continent": "africa", "confederation": "CAF",
        "strictness": 6.5, "card_avg": 3.9, "penalty_rate": 0.24, "var_overturn": 0.09,
        "style": "适中",
        "same_continent_bonus": {"africa": 0.16},  # 非洲裁判对非洲球队有利
        "continent_bias": {"europe": -0.06},
        "conflict_nations": [],
        "favor_nations": ["Morocco", "Senegal", "Nigeria", "Cameroon"],
        "major_tournaments": 5,
        "wc_experience": 2,
    },
    "REF_AF_002": {
        "name": "扬尼·西卡兹韦", "name_en": "Janny Sikazwe",
        "country": "Zambia", "continent": "africa", "confederation": "CAF",
        "strictness": 5.5, "card_avg": 3.0, "penalty_rate": 0.20, "var_overturn": 0.07,
        "style": "宽松",
        "same_continent_bonus": {"africa": 0.14},
        "continent_bias": {},
        "conflict_nations": [],
        "favor_nations": ["Morocco", "Ivory Coast", "Cameroon", "Ghana"],
        "major_tournaments": 6,
        "wc_experience": 2,
    },

    # ===== 大洋洲裁判 =====
    "REF_OC_001": {
        "name": "马修·康格", "name_en": "Matthew Conger",
        "country": "New Zealand", "continent": "oceania", "confederation": "OFC",
        "strictness": 6.0, "card_avg": 3.4, "penalty_rate": 0.23, "var_overturn": 0.10,
        "style": "适中偏松",
        "same_continent_bonus": {"oceania": 0.10, "asia": 0.08},
        "continent_bias": {},
        "conflict_nations": [],
        "favor_nations": ["Australia", "New Zealand"],
        "major_tournaments": 3,
        "wc_experience": 1,
    },
}


def get_referee(ref_id):
    """获取裁判信息"""
    return WC2026_REFEREES.get(ref_id)


def calculate_referee_impact(referee_id, home_team, away_team, home_continent, away_continent):
    """
    计算裁判对比赛的影响
    返回: (主队影响分, 客队影响分, 影响描述)
    """
    ref = WC2026_REFEREES.get(referee_id)
    if not ref:
        return (0, 0, "_NO_REF_DATA_")

    home_impact = 0.0
    away_impact = 0.0
    factors = []

    # 1. 东道主裁判加成 (如果是东道主国家的裁判)
    if ref.get("is_host_nation_ref"):
        if home_team in ["United States", "Mexico", "Canada"]:
            home_impact += 0.25
            factors.append(t("ref_factor_host_home"))
        elif away_team in ["United States", "Mexico", "Canada"]:
            away_impact += 0.15
            factors.append(t("ref_factor_host_away"))

    # 2. 同大洲偏好
    ref_continent = ref["continent"]
    if home_continent == ref_continent:
        bonus = ref["same_continent_bonus"].get(home_continent, 0.10)
        home_impact += bonus
        factors.append(t("ref_factor_continent_home") % bonus)
    if away_continent == ref_continent:
        bonus = ref["same_continent_bonus"].get(away_continent, 0.10)
        away_impact += bonus
        factors.append(t("ref_factor_continent_away") % bonus)

    # 3. 大洲偏好/偏见
    for continent, bias in ref.get("continent_bias", {}).items():
        if home_continent == continent:
            home_impact += bias
            if bias > 0:
                factors.append(t("ref_factor_bias_home") % bias)
            else:
                factors.append(t("ref_factor_penalty_home") % bias)
        if away_continent == continent:
            away_impact += bias
            if bias > 0:
                factors.append(t("ref_factor_bias_away") % bias)
            else:
                factors.append(t("ref_factor_penalty_away") % bias)

    # 4. 特定国家偏好/冲突
    favor_nations = ref.get("favor_nations", [])
    conflict_nations = ref.get("conflict_nations", [])

    if home_team in favor_nations:
        home_impact += 0.12
        factors.append(t("ref_factor_pref_home"))
    if away_team in favor_nations:
        away_impact += 0.12
        factors.append(t("ref_factor_pref_away"))

    if home_team in conflict_nations:
        home_impact -= 0.20
        factors.append(t("ref_factor_conflict_home"))
    if away_team in conflict_nations:
        away_impact -= 0.20
        factors.append(t("ref_factor_conflict_away"))

    # 5. 执法风格对比赛的影响
    strictness = ref["strictness"]
    penalty_rate = ref["penalty_rate"]

    if penalty_rate > 0.28:
        home_impact += 0.08
        factors.append(t("ref_factor_high_pen"))

    # 6. 世界杯经验
    wc_exp = ref.get("wc_experience", 0)
    if wc_exp >= 4:
        home_impact -= 0.05
        factors.append(t("ref_factor_veteran"))

    impact_desc = "; ".join(factors) if factors else t("ref_factor_no_impact")

    return (home_impact, away_impact, impact_desc)


def get_referee_style_impact(strictness):
    """
    根据裁判执法风格，判断对比赛风格的影响
    返回: (进球数影响, 黄牌数影响)
    """
    goal_impact = 0
    card_impact = 0

    if strictness >= 7.5:
        goal_impact = -0.1  # 严格的裁判打断比赛，进球数略少
        card_impact = +1.0   # 黄牌多
    elif strictness >= 6.5:
        goal_impact = 0
        card_impact = +0.5
    else:
        goal_impact = +0.15  # 宽松的裁判比赛更流畅，进球多
        card_impact = -0.5

    return (goal_impact, card_impact)


if __name__ == "__main__":
    # 测试裁判影响计算
    print("裁判因素测试:")
    print("-" * 50)

    # 测试：美伊比赛，美国裁判
    hi, ai, desc = calculate_referee_impact(
        "REF_NA_001", "United States", "Iran", "north_america", "asia"
    )
    print(f"美伊比赛(美国裁判): 主队{hi:.2f}, 客队{ai:.2f}")
    print(f"  影响因素: {desc}")
    print()

    # 测试：巴阿比赛，巴西裁判
    hi, ai, desc = calculate_referee_impact(
        "REF_SA_001", "Brazil", "Argentina", "south_america", "south_america"
    )
    print(f"巴阿比赛(巴西裁判): 主队{hi:.2f}, 客队{ai:.2f}")
    print(f"  影响因素: {desc}")
    print()

    # 测试：日韩比赛，中国裁判
    hi, ai, desc = calculate_referee_impact(
        "REF_AS_002", "Japan", "South Korea", "asia", "asia"
    )
    print(f"日韩比赛(中国裁判): 主队{hi:.2f}, 客队{ai:.2f}")
    print(f"  影响因素: {desc}")
