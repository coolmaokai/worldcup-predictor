"""
i18n 国际化模块 — 中英文双语支持
=================================
用法:
    from i18n import t, set_lang, get_lang, toggle_lang
    t("home_team")  # 返回当前语言的字符串
"""

_LANG = "en"  # 默认英文

# ── 翻译字典 ──
_STRINGS = {
    # ── 标题/状态 ──
    "app_title":         {"en": "World Cup Match Predictor v9.0 Pro",         "cn": "世界杯赛果预测系统 v9.0 Pro"},
    "header_title":      {"en": "World Cup Match Predictor",                  "cn": "世界杯赛果预测系统"},
    "header_version":    {"en": " v9.0 Pro",                                   "cn": " v9.0 专业版"},
    "status_ready":      {"en": "Ready",                                       "cn": "就绪"},
    "status_loading":    {"en": "Loading...",                                  "cn": "加载中..."},
    "status_no_data":    {"en": "No Data",                                     "cn": "无数据"},
    "status_loaded":     {"en": "Loaded %d matches",                         "cn": "已加载%d场"},
    "status_analyzing":  {"en": "Analyzing (10 dimensions)...",                "cn": "10维度分析中..."},
    "status_done":       {"en": "Analysis Complete",                           "cn": "分析完成"},
    "status_computing":  {"en": "Computing picks...",                          "cn": "计算串关推荐..."},
    "status_picks_done": {"en": "Picks Ready",                                 "cn": "串关推荐完成"},
    "status_no_match":   {"en": "No Matches",                                  "cn": "无比赛"},

    # ── 控制栏 ──
    "select_match":      {"en": "Select Match:",                              "cn": "选择比赛："},
    "refresh":           {"en": "Refresh",                                     "cn": "刷新赛程"},
    "referee_this":      {"en": "  Referee:",                                  "cn": "  本场裁判："},
    "full_predict":      {"en": "Full Analysis",                               "cn": "综合预测"},
    "today_picks":       {"en": "Today's Picks",                               "cn": "今日串关推荐"},
    "lang_toggle":       {"en": "中文",                                         "cn": "EN"},

    # ── 区块标题 ──
    "sec_match_info":    {"en": "Match Info",                                  "cn": "比赛信息"},
    "sec_radar":         {"en": "Score Radar (10 Dimensions)",                 "cn": "综合评分雷达图（10维度）"},
    "sec_dim_detail":    {"en": "Dimension Details",                           "cn": "多维度评分详情"},
    "sec_prediction":    {"en": "Prediction (10-Dim Composite)",               "cn": "预测结果（10维度综合）"},
    "sec_ai_report":     {"en": "Deep Analysis Report",                        "cn": "深度分析报告"},
    "sec_referee":       {"en": "Referee Impact",                              "cn": "裁判影响分析"},

    # ── 比赛信息标签 ──
    "home_team":         {"en": "Home",                                        "cn": "主队"},
    "away_team":         {"en": "Away",                                        "cn": "客队"},
    "match_time":        {"en": "Time",                                        "cn": "比赛时间"},
    "venue":             {"en": "Venue",                                       "cn": "场地"},
    "city":              {"en": "City",                                        "cn": "城市"},
    "home_rank":         {"en": "H-Rank",                                      "cn": "主队排名"},
    "home_value":        {"en": "H-Value",                                     "cn": "主队身价"},
    "home_form":         {"en": "H-Form",                                      "cn": "主队近况"},
    "away_rank":         {"en": "A-Rank",                                      "cn": "客队排名"},
    "away_value":        {"en": "A-Value",                                     "cn": "客队身价"},
    "away_form":         {"en": "A-Form",                                      "cn": "客队近况"},
    "weather":           {"en": "Weather",                                     "cn": "天气"},
    "temperature":       {"en": "Temp",                                        "cn": "温度"},
    "humidity":          {"en": "Humidity",                                    "cn": "湿度"},
    "home_odds":         {"en": "H-Odds",                                      "cn": "主胜赔率"},
    "draw_odds":         {"en": "D-Odds",                                      "cn": "平局赔率"},
    "away_odds":         {"en": "A-Odds",                                      "cn": "客胜赔率"},
    "home_capital":      {"en": "H-Capital",                                   "cn": "主队资本"},
    "rivalry":           {"en": "Rivalry",                                     "cn": "战意对比"},
    "away_capital":      {"en": "A-Capital",                                   "cn": "客队资本"},
    "host_info":         {"en": "Host",                                        "cn": "东道主"},
    "next_host":         {"en": "Next Host",                                   "cn": "下届主办"},
    "sponsor":           {"en": "Sponsor",                                     "cn": "赞助关联"},

    # ── 维度名称 ──
    "dim_ranking":       {"en": "Rank",         "cn": "排名"},
    "dim_value":         {"en": "Value",        "cn": "身价"},
    "dim_form":          {"en": "Form",         "cn": "近期状态"},
    "dim_player":        {"en": "Player",       "cn": "球员状态"},
    "dim_h2h":           {"en": "H2H",          "cn": "历史交锋"},
    "dim_venue":         {"en": "Venue",        "cn": "场地因素"},
    "dim_weather":       {"en": "Weather",      "cn": "天气影响"},
    "dim_odds":          {"en": "Odds",         "cn": "赔率分析"},
    "dim_capital":       {"en": "Capital",      "cn": "资本介入"},
    "dim_rivalry":       {"en": "Rivalry",      "cn": "战意对比"},
    "dim_referee":       {"en": "Referee",      "cn": "裁判因素"},

    # ── 预测区 ──
    "home_win":          {"en": "HOME WIN",     "cn": "主胜"},
    "away_win":          {"en": "AWAY WIN",     "cn": "客胜"},
    "draw":              {"en": "Draw",         "cn": "平局："},
    "wait_analysis":     {"en": "Waiting...",   "cn": "等待分析"},
    "pred_score":        {"en": "Score: ",      "cn": "预测比分: "},
    "pred_basis":        {"en": "Basis: ",      "cn": "10维度依据: "},

    # ── 预测结果文字 ──
    "result_home_win":   {"en": "Home Win",     "cn": "主胜"},
    "result_away_win":   {"en": "Away Win",     "cn": "客胜"},
    "result_draw":       {"en": "Draw",         "cn": "平局"},

    # ── 裁判面板 ──
    "ref_name":          {"en": "Referee:",     "cn": "裁判："},
    "ref_style":         {"en": "Style:",       "cn": "风格："},
    "ref_impact":        {"en": "Impact:",      "cn": "影响："},
    "ref_home_adj":      {"en": "Home Adj:",    "cn": "主队加分："},
    "ref_away_adj":      {"en": "Away Adj:",    "cn": "客队加分："},
    "ref_auto":          {"en": "Auto",         "cn": "自动选择"},
    "ref_unknown":       {"en": "Unknown",      "cn": "未知"},
    "ref_no_impact":     {"en": "No referee impact",                        "cn": "无指定裁判影响"},
    "ref_pending":       {"en": "Pending",      "cn": "待确认"},
    "ref_no_data":        {"en": "No referee data","cn": "无裁判数据"},

    # ── 裁判影响因素描述 ──
    "ref_factor_host_home":    {"en": "Host nation referee, home team +0.25",       "cn": "东道主裁判，主队受益+0.25"},
    "ref_factor_host_away":    {"en": "Host nation referee, away team +0.15",       "cn": "东道主裁判，客队受益+0.15"},
    "ref_factor_continent_home":{"en": "Same continent as referee, +%.2f",          "cn": "主队与裁判同大洲，+%.2f"},
    "ref_factor_continent_away":{"en": "Same continent as referee, +%.2f",          "cn": "客队与裁判同大洲，+%.2f"},
    "ref_factor_bias_home":    {"en": "Referee favors home continent, +%.2f",       "cn": "主队大洲偏好，+%.2f"},
    "ref_factor_bias_away":    {"en": "Referee favors away continent, +%.2f",       "cn": "客队大洲偏好，+%.2f"},
    "ref_factor_penalty_home":  {"en": "Referee penalizes home continent, %.2f",    "cn": "主队大洲偏见，%.2f"},
    "ref_factor_penalty_away":  {"en": "Referee penalizes away continent, %.2f",   "cn": "客队大洲偏见，%.2f"},
    "ref_factor_pref_home":    {"en": "Referee prefers home team country, +0.12", "cn": "主队是裁判偏好国家，+0.12"},
    "ref_factor_pref_away":     {"en": "Referee prefers away team country, +0.12", "cn": "客队是裁判偏好国家，+0.12"},
    "ref_factor_conflict_home": {"en": "Referee conflict with home country, -0.20","cn": "主队是裁判冲突国家，-0.20"},
    "ref_factor_conflict_away": {"en": "Referee conflict with away country, -0.20","cn": "客队是裁判冲突国家，-0.20"},
    "ref_factor_high_pen":      {"en": "High penalty rate, attackers benefit",     "cn": "高点球判罚率，进攻方略受益"},
    "ref_factor_veteran":       {"en": "Veteran referee, home advantage reduced", "cn": "资深裁判，主场优势略减"},
    "ref_factor_no_impact":     {"en": "No significant referee impact",           "cn": "无明显裁判影响"},

    # ── AI 分析框 ──
    "ai_placeholder":    {"en": "Click 'Full Analysis' to run 10-dimension scoring (incl. odds deep-learning + referee factor + rivalry),\nand get a complete match prediction report.",
                          "cn": "点击「综合预测」按钮，系统将进行10维度评分分析（含赔率深度学习+裁判因素+战意对比），\n给出完整的比赛预测报告。"},

    # ── 弹窗/提示 ──
    "warn_select_match": {"en": "Please select a match first",               "cn": "请先选择一场比赛"},
    "info_no_picks":     {"en": "No matches available for picks",            "cn": "暂无可推荐的比赛"},
    "match_finished":    {"en": "Finished",                                  "cn": "已结束"},

    # ── 分析报告关键词 ──
    "rpt_title":         {"en": "Deep Analysis Report",                      "cn": "深度分析报告"},
    "rpt_composite":     {"en": "Composite: Home %.2f  vs  Away %.2f",       "cn": "综合得分：主队 %.2f  vs  客队 %.2f"},
    "rpt_winrate":       {"en": "Win Rate: Home %d%% | Draw %d%% | Away %d%%","cn": "胜率分布：主胜 %d%% | 平局 %d%% | 客胜 %d%%"},
    "rpt_result":        {"en": "Result: %s",                                "cn": "预测结果：%s"},
    "rpt_score":         {"en": "Score: %s",                                 "cn": "预测比分：%s"},
    "rpt_expected_goals":{"en": "Expected Goals: %.1f",                      "cn": "预期进球：%.1f球"},
    "rpt_basis":         {"en": "Basis: %s",                                 "cn": "分析依据：%s"},
    "rpt_dim_detail":    {"en": "Dimension Breakdown:",                      "cn": "各维度评分明细："},
    "rpt_home_adv":      {"en": " *Home+",                                   "cn": "★主队优"},
    "rpt_away_adv":      {"en": " *Away+",                                   "cn": "★客队优"},
    "rpt_even":          {"en": "  Even",                                    "cn": "  势均力敌"},
    "rpt_ref_analysis":  {"en": "Referee: %s (%s)",                          "cn": "裁判分析：%s（%s）"},
    "rpt_ref_style":     {"en": "Style: %s  Strictness: %s",                 "cn": "执法风格：%s  严格度：%s"},
    "rpt_ref_cards":     {"en": "Yellow/match: %s  Penalty%%: %s",           "cn": "场均黄牌：%s  点球率：%s"},
    "rpt_ref_detail":    {"en": "Impact: %s",                                "cn": "影响详情：%s"},
    "rpt_odds_deep":     {"en": "Odds Deep Analysis:",                       "cn": "赔率深度分析："},
    "rpt_risk":          {"en": "Risk Warning:",                             "cn": "风险提示："},
    "rpt_risk_hot":      {"en": "  * Hot side win rate too high, beware upset",  "cn": "  · 热门方胜率过高，需防范冷门"},
    "rpt_risk_draw":     {"en": "  * High draw probability, hedge needed",       "cn": "  · 平局概率较高，防平必要"},
    "rpt_risk_close":    {"en": "  * Teams evenly matched, outcome uncertain",   "cn": "  · 双方实力接近，结果难料"},
    "rpt_risk_over":     {"en": "  * Expected over, watch goals",                "cn": "  · 预期大球，关注进球数"},
    "rpt_risk_under":    {"en": "  * Expected under, watch defense",             "cn": "  · 预期小球，关注防守"},
    "rpt_disclaimer":    {"en": "Note: Based on 10-dimension weighted model, for reference only", "cn": "提示：本分析基于10维度加权模型，仅供参考"},

    # ── 串关窗口 ──
    "picks_title":       {"en": "Today's Picks",                              "cn": "今日串关推荐"},
    "picks_n_legs":      {"en": "  %d-fold  ",                                "cn": "  %d串1  "},
    "picks_header":      {"en": "  %d-fold Picks (sorted by confidence)\n  Date: %s\n", "cn": "  %d串1 推荐（按置信度排序）\n  日期：%s\n"},
    "picks_rank":        {"en": "  Pick #%d  %s  Avg Confidence: %.1f%%\n",  "cn": "  推荐第%d组  %s  平均置信度：%.1f%%\n"},
    "picks_leg":         {"en": "  Leg %d: %s vs %s\n       Pick: %s  Score: %s  Conf: %.1f%%  Odds: %s\n", "cn": "  第%d场：%s vs %s\n       推荐：%s  比分：%s  置信度：%.1f%%  赔率：%s\n"},
    "picks_total_odds":  {"en": "\n  Total Odds: %.2f\n",                    "cn": "\n  串关总赔率：%.2f\n"},

    # ── 雷达图标签 ──
    "radar_home":        {"en": "Home",        "cn": "主队"},
    "radar_away":        {"en": "Away",        "cn": "客队"},
    "radar_labels":      {"en": ["Rank","Value","Form","Player","H2H","Venue","Weather","Odds","Capital","Rivalry","Referee"],
                          "cn": ["排名","身价","近期","球员","交锋","场地","天气","赔率","资本","战意","裁判"]},

    # ── 大小球 ──
    "over":              {"en": "O",           "cn": "大"},
    "under":             {"en": "U",           "cn": "小"},
    "no_rivalry":        {"en": "No rivalry",  "cn": "无宿敌关系"},
    "no_sponsor":        {"en": "None",        "cn": "无直接关联"},

    # ── 分析依据字符串（会直接出现在报告里）──
    "basis_rank_big":    {"en": "Huge rank gap +0.7",     "cn": "排名悬殊+0.7"},
    "basis_rank_mid":    {"en": "Large rank gap +0.5",    "cn": "排名差距大+0.5"},
    "basis_rank_sml":    {"en": "Moderate rank gap +0.3", "cn": "排名差距较大+0.3"},
    "basis_rank_tny":    {"en": "Slight rank gap +0.15",  "cn": "排名有差距+0.15"},
    "basis_attack":      {"en": "Both attacking +0.4",    "cn": "双方进攻火热+0.4"},
    "basis_def_weak":    {"en": "Defensive frailties +0.3","cn": "防守端有漏洞+0.3"},
    "basis_def_solid":   {"en": "Both defenses solid -0.4","cn": "双方防守稳固-0.4"},
    "basis_draw_high":   {"en": "High draw prob -0.3",    "cn": "平局概率高-0.3"},
    "basis_draw_low_ou": {"en": "Low draw odds → under -0.2", "cn": "平赔低预期小-0.2"},
    "basis_draw_high_ou":{"en": "High draw odds → over +0.15","cn": "平赔高预期大+0.15"},
    "basis_value_big":   {"en": "Huge value gap +0.35",   "cn": "身价悬殊+0.35"},

    "basis_expected":    {"en": "Expected %.1f goals",    "cn": "预期%.1f球"},
    "basis_rank_diff":   {"en": "Rank diff %d",           "cn": "排名差%d位"},
    "basis_form":        {"en": "Recent %dW vs %dW",     "cn": "近况%d胜vs%d胜"},
    "basis_draw_pct":    {"en": "Draw prob %d%%",         "cn": "平局概率%d%%"},

    # ── 大小球结果 ──
    "ou_over":           {"en": "O",           "cn": "大"},
    "ou_under":          {"en": "U",           "cn": "小"},

    # ── 比赛列表格式 ──
    "match_fmt_done":    {"en": "%s %s-%s %s  [Finished]",   "cn": "%s %s-%s %s  [已结束]"},
    "match_fmt_scheduled":{"en": "%s vs %s  (%s)",            "cn": "%s vs %s  (%s)"},
}


def set_lang(lang: str):
    global _LANG
    _LANG = lang

def get_lang() -> str:
    return "en"

def toggle_lang() -> str:
    global _LANG
    _LANG = "en"
    return _LANG

def t(key, *args) -> str:
    """翻译函数，支持格式化参数"""
    entry = _STRINGS.get(key)
    if not entry:
        return key
    text = entry.get(_LANG, entry.get("en", key))
    if args:
        try:
            text = text % args if "%" in text and not isinstance(text, list) else text
        except (TypeError, ValueError):
            pass
    return text

def tf(key, *args) -> str:
    """翻译并格式化（显式版本）"""
    entry = _STRINGS.get(key)
    if not entry:
        return key
    text = entry.get(_LANG, entry.get("en", key))
    if args:
        try:
            text = text % args
        except (TypeError, ValueError):
            pass
    return text
