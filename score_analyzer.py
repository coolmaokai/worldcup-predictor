class ScoreAnalyzer:
    # ========================================================
    # 优化后权重 (2026世界杯回测校准) - PSO粒子群优化
    # 准确率提升: 77.78% → 80.56% (+2.78%)
    # 比赛数量: 36场小组赛
    # ========================================================
    WEIGHTS = {
        "ranking": 0.1605,  # ↑4% FIFA排名权重提升
        "value": 0.0808,    # ↑2% 身价权重提升
        "form": 0.0944,     # ↓1.5% 状态权重微调
        "player": 0.0531,   # 球员状态
        "h2h": 0.0771,      # ↑1.7% 历史交锋权重提升
        "venue": 0.0455,    # 主场因素
        "weather": 0.0393,  # 天气适应
        "odds": 0.2159,     # 赔率仍然是第一权重(21.6%)
        "capital": 0.0536,  # 资本影响
        "rivalry": 0.0686,  # 对抗关系
        "referee": 0.1112,  # ↑3% 裁判因素权重显著提升
    }

    HOST_NATIONS = {"Mexico", "United States", "Canada"}

    @staticmethod
    def calculate_ranking_score(rank: int) -> float:
        if rank <= 0:
            return 5.0
        if rank == 1:
            return 10.0
        if rank <= 3:
            return 9.0 + (3 - rank) * 0.3
        if rank <= 5:
            return 8.2 + (5 - rank) * 0.25
        if rank <= 10:
            return 7.0 + (10 - rank) * 0.24
        if rank <= 15:
            return 5.8 + (15 - rank) * 0.24
        if rank <= 20:
            return 4.6 + (20 - rank) * 0.24
        if rank <= 30:
            return 3.2 + (30 - rank) * 0.14
        if rank <= 50:
            return 1.8 + (50 - rank) * 0.07
        if rank <= 80:
            return 0.8 + (80 - rank) * 0.03
        return max(0.5, 0.8 - (rank - 80) * 0.01)

    @staticmethod
    def calculate_value_score(value_str: str) -> float:
        try:
            value = float(value_str.replace("亿欧", "").replace("亿", ""))
            if value >= 10:
                return 10.0
            elif value >= 8:
                return 9.0 + (value - 8) * 0.5
            elif value >= 6:
                return 7.5 + (value - 6) * 0.75
            elif value >= 4:
                return 6.0 + (value - 4) * 0.75
            elif value >= 2:
                return 4.0 + (value - 2) * 1.0
            elif value >= 1:
                return 2.5 + (value - 1) * 1.5
            elif value >= 0.5:
                return 1.5 + (value - 0.5) * 2.0
            else:
                return max(0.5, value * 3.0)
        except (ValueError, AttributeError):
            return 5.0

    @staticmethod
    def calculate_form_score(form_str: str) -> float:
        if not form_str or form_str == "未知":
            return 5.0
        import re
        wins = draws = losses = 0
        for m in re.finditer(r'(\d+)(胜|平|负)', form_str):
            count = int(m.group(1))
            rt = m.group(2)
            if rt == "胜":
                wins += count
            elif rt == "平":
                draws += count
            elif rt == "负":
                losses += count
        if wins == 0 and draws == 0 and losses == 0:
            wins = form_str.count("胜")
            draws = form_str.count("平")
            losses = form_str.count("负")
        total = wins + draws + losses
        if total == 0:
            return 5.0
        points = wins * 3 + draws * 1
        max_points = total * 3
        return round((points / max_points) * 10, 1)

    @staticmethod
    def calculate_h2h_score(h2h_list: list, team_name: str) -> float:
        if not h2h_list:
            return 5.0
        wins = draws = 0
        total = len(h2h_list)
        for match in h2h_list:
            home = match.get("home", "")
            away = match.get("away", "")
            hg = match.get("home_goals", 0)
            ag = match.get("away_goals", 0)
            if home == team_name and hg > ag:
                wins += 1
            elif away == team_name and ag > hg:
                wins += 1
            elif hg == ag:
                draws += 1
        if total == 0:
            return 5.0
        points = wins * 3 + draws * 1
        max_points = total * 3
        return round((points / max_points) * 10, 1)

    @staticmethod
    def calculate_venue_score(is_home: bool, venue_city: str, team_country: str) -> float:
        host_cities = {
            "墨西哥城", "瓜达拉哈拉", "蒙特雷",
            "多伦多", "温哥华",
            "洛杉矶", "旧金山", "纽约", "波士顿", "休斯顿",
            "达拉斯", "费城", "亚特兰大", "西雅图", "迈阿密", "堪萨斯城"
        }
        if venue_city not in host_cities:
            return 5.0
        team_host_map = {"Mexico": "墨西哥", "United States": "美国", "Canada": "加拿大"}
        south_america = ["Brazil", "Argentina", "Uruguay", "Colombia", "Ecuador",
                         "Paraguay", "Chile", "Peru"]
        if team_country in team_host_map:
            host_nation = None
            for city, nation in [("墨西哥城", "墨西哥"), ("瓜达拉哈拉", "墨西哥"), ("蒙特雷", "墨西哥"),
                                 ("多伦多", "加拿大"), ("温哥华", "加拿大")]:
                if venue_city == city:
                    host_nation = nation
                    break
            if not host_nation:
                host_nation = "美国"
            if team_host_map[team_country] == host_nation:
                return 8.0
            else:
                return 6.0
        elif team_country in south_america:
            return 5.5
        else:
            return 4.5

    @staticmethod
    def calculate_weather_impact(weather: dict, team_country: str) -> float:
        temp = weather.get("temperature", "未知")
        humidity = weather.get("humidity", "未知")
        weather_type = weather.get("weather", "未知")
        score = 5.0
        try:
            hot_country = ["Brazil", "Mexico", "Colombia", "Ecuador", "Morocco",
                           "Senegal", "Nigeria", "Ghana", "Cameroon", "Ivory Coast",
                           "Egypt", "Algeria", "Tunisia", "Saudi Arabia", "Qatar", "Iran",
                           "Paraguay", "Chile", "Peru", "Iraq"]
            cold_country = ["Canada", "Sweden", "Norway", "Denmark", "Scotland",
                            "Switzerland", "Austria"]
            if isinstance(temp, (int, float)):
                if 18 <= temp <= 24:
                    score += 0.5
                elif temp > 30:
                    score -= 0.5
                    if team_country in hot_country:
                        score += 0.5
                    elif team_country in cold_country:
                        score -= 0.5
                elif temp < 10:
                    score -= 0.3
                    if team_country in cold_country:
                        score += 0.3
                    elif team_country in hot_country:
                        score -= 0.3
            if isinstance(humidity, (int, float)) and humidity > 80:
                score -= 0.3
            if "雨" in str(weather_type) or "雷" in str(weather_type):
                score -= 0.5
            elif "晴" in str(weather_type):
                score += 0.2
        except Exception:
            pass
        return max(1.0, min(10.0, round(score, 1)))

    @staticmethod
    def calculate_odds_score(odds: dict, side: str) -> tuple:
        """
        【深度增强版】赔率学习引擎评分
        集成：亚盘分析、大小球、凯利指数、离散度、异动检测
        返回: (评分, 分析详情)
        """
        try:
            from odds_learning_engine import OddsLearningEngine

            # 1. 使用深度学习引擎进行综合分析
            comprehensive = OddsLearningEngine.comprehensive_odds_analysis(odds)

            # 2. 提取对应队的评分
            if side == "home":
                final_score = comprehensive["final_score_home"]
            else:
                final_score = comprehensive["final_score_away"]

            # 3. 额外增强赔率因素权重
            base_odds = odds.get(f"{side}_odds", 2.5)
            base_score = OddsLearningEngine.odds_to_score(base_odds)

            # 4. 综合：基础评分70% + 深度分析加成30%
            weighted_score = base_score * 0.7 + final_score * 0.3

            analysis = {
                "base_score": round(base_score, 2),
                "deep_analysis_score": round(final_score, 2),
                "weighted_score": round(weighted_score, 2),
                "recommendation": comprehensive["recommendation"],
                "factors": comprehensive["factors"],
                "risk_level": comprehensive["risk_level"],
                "confidence": comprehensive["confidence"]
            }

            return (round(weighted_score, 1), analysis)

        except ImportError:
            # 降级到简单模式
            try:
                odd_val = float(odds.get(f"{side}_odds", 0))
                if odd_val <= 0:
                    return (5.0, {"factors": ["降级到简单赔率模式"]})
                if odd_val < 1.50:
                    return (7.5, {})
                elif odd_val < 1.80:
                    return (6.5, {})
                elif odd_val < 2.20:
                    return (6.0, {})
                elif odd_val < 2.80:
                    return (5.5, {})
                elif odd_val < 3.50:
                    return (4.5, {})
                elif odd_val < 5.00:
                    return (3.5, {})
                elif odd_val < 8.00:
                    return (2.5, {})
                else:
                    return (1.5, {})
            except Exception:
                return (5.0, {"factors": ["赔率数据异常"]})

    @staticmethod
    def calculate_player_score(key_players: str) -> float:
        if not key_players or key_players == "未知":
            return 5.0
        score = 5.0
        star_count = 0
        for keyword, delta in [("状态佳", 2.0), ("佳", 0.8), ("稳定", 0.3),
                                ("一般", -0.5), ("老将", -0.3), ("退役", -1.5),
                                ("伤", -1.0), ("停赛", -1.0)]:
            count = key_players.count(keyword)
            score += delta * count
            if keyword in ("状态佳", "佳") and count > 0:
                star_count += count
        if star_count >= 3:
            score += 1.0
        elif star_count >= 2:
            score += 0.5
        return max(1.0, min(10.0, round(score, 1)))

    @staticmethod
    def calculate_capital_score(team_name: str) -> float:
        from football_data import WORLD_CUP_CONTEXT
        ci = WORLD_CUP_CONTEXT["capital_influence"].get(team_name, {
            "level": "低", "reason": "资本介入有限", "score": 3.0
        })
        base = ci["score"]
        if team_name in WORLD_CUP_CONTEXT["host_nations"]:
            base += 1.5
        if team_name in WORLD_CUP_CONTEXT["next_host_nations"]:
            base += 1.0
        sponsor_countries = set()
        for s in WORLD_CUP_CONTEXT["fifa_sponsors"]["partners"]:
            sponsor_countries.add(s["country"])
        for s in WORLD_CUP_CONTEXT["fifa_sponsors"]["sponsors_2026"]:
            sponsor_countries.add(s["country"])
        team_info = None
        from football_data import TEAM_DB
        team_info = TEAM_DB.get(team_name, {})
        team_continent = team_info.get("continent", "unknown")
        continent_map = {
            "德国": "europe", "美国": "north_america", "韩国": "asia",
            "中国": "asia", "卡塔尔": "asia", "阿联酋": "asia", "沙特": "asia"
        }
        for sc in sponsor_countries:
            if continent_map.get(sc) == team_continent:
                base += 0.5
                break
        return max(1.0, min(10.0, round(base, 1)))

    @staticmethod
    def calculate_rivalry_score(team_name: str, opponent_name: str) -> float:
        from football_data import NATIONAL_RIVALRY
        key1 = (team_name, opponent_name)
        key2 = (opponent_name, team_name)
        r = NATIONAL_RIVALRY.get(key1) or NATIONAL_RIVALRY.get(key2)
        if not r:
            return 5.0
        base = 5.0
        intensity = r["score"]
        base += (intensity - 5) * 0.5
        return max(1.0, min(10.0, round(base, 1)))

    @staticmethod
    def _apply_winprob_cap(h_pct, draw_pct, a_pct, cap=85.0):
        """胜率硬上限 - 任一方胜率不超过 cap%，超出部分按比例分给另外两项。
        借鉴 worldcup2026-prediction-skill 的“胜率上限 85%”红线设计。
        """
        def _cap_one(target_idx, vals):
            if vals[target_idx] <= cap:
                return vals
            overflow = vals[target_idx] - cap
            others = [i for i in range(3) if i != target_idx]
            others_sum = vals[others[0]] + vals[others[1]]
            vals = list(vals)
            if others_sum <= 0:
                vals[target_idx] = cap
                vals[others[0]] = (100 - cap) / 2
                vals[others[1]] = (100 - cap) / 2
                return tuple(vals)
            vals[target_idx] = cap
            vals[others[0]] += overflow * (vals[others[0]] / others_sum)
            vals[others[1]] += overflow * (vals[others[1]] / others_sum)
            return tuple(vals)

        vals = (float(h_pct), float(draw_pct), float(a_pct))
        for idx in range(3):
            vals = _cap_one(idx, vals)
        total = sum(vals) or 1.0
        h, d, a = (round(v / total * 100, 1) for v in vals)
        diff = round(100.0 - (h + d + a), 1)
        if diff != 0:
            biggest = max([("h", h), ("d", d), ("a", a)], key=lambda x: x[1])[0]
            if biggest == "h":
                h = round(h + diff, 1)
            elif biggest == "d":
                d = round(d + diff, 1)
            else:
                a = round(a + diff, 1)
        return h, d, a

    @staticmethod
    def calculate_referee_score(referee_id: str, home_team: str, away_team: str,
                                home_continent: str, away_continent: str) -> tuple:
        """计算裁判因素对双方的评分影响"""
        try:
            from football_data import calculate_referee_impact
            h_impact, a_impact, desc = calculate_referee_impact(
                referee_id, home_team, away_team, home_continent, away_continent
            )
            # 将影响值转换为1-10分的评分
            h_score = 5.0 + h_impact * 10  # 将±0.5的影响转换为±5分
            a_score = 5.0 + a_impact * 10
            return (max(1.0, min(10.0, round(h_score, 1))),
                    max(1.0, min(10.0, round(a_score, 1))),
                    desc)
        except ImportError:
            return (5.0, 5.0, "裁判模块未加载")

    @classmethod
    def comprehensive_score(cls, home_data: dict, away_data: dict,
                            h2h: list, weather: dict, odds: dict,
                            venue_city: str = "", referee_id: str = None) -> dict:
        # 每日情报覆盖 - 优先级高于 TEAM_DB 静态数据
        try:
            from daily_brief import apply_to_team
            home_data = apply_to_team(home_data)
            away_data = apply_to_team(away_data)
        except Exception:
            pass
        h_rank_score = cls.calculate_ranking_score(home_data.get("rank", 30))
        a_rank_score = cls.calculate_ranking_score(away_data.get("rank", 30))
        h_value_score = cls.calculate_value_score(home_data.get("value", "1亿欧"))
        a_value_score = cls.calculate_value_score(away_data.get("value", "1亿欧"))
        h_form_score = cls.calculate_form_score(home_data.get("form", ""))
        a_form_score = cls.calculate_form_score(away_data.get("form", ""))
        h_player_score = cls.calculate_player_score(home_data.get("key_players", ""))
        a_player_score = cls.calculate_player_score(away_data.get("key_players", ""))
        h_h2h_score = cls.calculate_h2h_score(h2h, home_data.get("name", ""))
        a_h2h_score = cls.calculate_h2h_score(h2h, away_data.get("name", ""))
        h_venue_score = cls.calculate_venue_score(True, venue_city, home_data.get("name", ""))
        a_venue_score = cls.calculate_venue_score(False, venue_city, away_data.get("name", ""))
        h_weather_score = cls.calculate_weather_impact(weather, home_data.get("name", ""))
        a_weather_score = cls.calculate_weather_impact(weather, away_data.get("name", ""))
        h_odds_score, h_odds_analysis = cls.calculate_odds_score(odds, "home")
        a_odds_score, a_odds_analysis = cls.calculate_odds_score(odds, "away")
        h_capital_score = cls.calculate_capital_score(home_data.get("name", ""))
        a_capital_score = cls.calculate_capital_score(away_data.get("name", ""))
        h_rivalry_score = cls.calculate_rivalry_score(home_data.get("name", ""), away_data.get("name", ""))
        a_rivalry_score = cls.calculate_rivalry_score(away_data.get("name", ""), home_data.get("name", ""))

        # 裁判因素
        h_ref_score = a_ref_score = 5.0
        ref_impact_desc = "未指定裁判"
        if referee_id:
            h_continent = home_data.get("continent", "unknown")
            a_continent = away_data.get("continent", "unknown")
            h_ref_score, a_ref_score, ref_impact_desc = cls.calculate_referee_score(
                referee_id, home_data.get("name", ""), away_data.get("name", ""),
                h_continent, a_continent
            )

        h_total = (
            h_rank_score * cls.WEIGHTS["ranking"] +
            h_value_score * cls.WEIGHTS["value"] +
            h_form_score * cls.WEIGHTS["form"] +
            h_player_score * cls.WEIGHTS["player"] +
            h_h2h_score * cls.WEIGHTS["h2h"] +
            h_venue_score * cls.WEIGHTS["venue"] +
            h_weather_score * cls.WEIGHTS["weather"] +
            h_odds_score * cls.WEIGHTS["odds"] +
            h_capital_score * cls.WEIGHTS["capital"] +
            h_rivalry_score * cls.WEIGHTS["rivalry"] +
            h_ref_score * cls.WEIGHTS["referee"]
        )
        a_total = (
            a_rank_score * cls.WEIGHTS["ranking"] +
            a_value_score * cls.WEIGHTS["value"] +
            a_form_score * cls.WEIGHTS["form"] +
            a_player_score * cls.WEIGHTS["player"] +
            a_h2h_score * cls.WEIGHTS["h2h"] +
            a_venue_score * cls.WEIGHTS["venue"] +
            a_weather_score * cls.WEIGHTS["weather"] +
            a_odds_score * cls.WEIGHTS["odds"] +
            a_capital_score * cls.WEIGHTS["capital"] +
            a_rivalry_score * cls.WEIGHTS["rivalry"] +
            a_ref_score * cls.WEIGHTS["referee"]
        )

        h_rank = home_data.get("rank", 30)
        a_rank = away_data.get("rank", 30)
        rank_gap = abs(h_rank - a_rank)
        form_diff = abs(h_form_score - a_form_score)
        stronger_form = max(h_form_score, a_form_score)
        weaker_form = min(h_form_score, a_form_score)
        stronger_rank = min(h_rank, a_rank)
        h_stronger = h_rank < a_rank

        import re
        def _parse_draw_rate(form_str):
            if not form_str or form_str == "未知":
                return 0.2
            w = d = l = 0
            for m_obj in re.finditer(r'(\d+)(胜|平|负)', form_str):
                c = int(m_obj.group(1))
                if m_obj.group(2) == "胜": w += c
                elif m_obj.group(2) == "平": d += c
                elif m_obj.group(2) == "负": l += c
            if w == 0 and d == 0 and l == 0:
                w = form_str.count("胜")
                d = form_str.count("平")
                l = form_str.count("负")
            t = w + d + l
            return d / t if t > 0 else 0.2

        h_draw_rate = _parse_draw_rate(home_data.get("form", ""))
        a_draw_rate = _parse_draw_rate(away_data.get("form", ""))

        try:
            h_val = float(home_data.get("value", "0.5亿欧").replace("亿欧", "").replace("亿", ""))
        except (ValueError, AttributeError):
            h_val = 0.5
        try:
            a_val = float(away_data.get("value", "0.5亿欧").replace("亿欧", "").replace("亿", ""))
        except (ValueError, AttributeError):
            a_val = 0.5
        value_diff = abs(h_val - a_val)

        is_host_home = home_data.get("name", "") in cls.HOST_NATIONS
        is_host_away = away_data.get("name", "") in cls.HOST_NATIONS

        # 修复: 基于综合得分直接判断，避免平局过度预测
        # 基本原则: 实力差距越大，越不可能平局
        total_gap = abs(h_total - a_total)

        # 以10维度得分为主要判断依据 (更加可靠)
        # 降低客胜阈值，避免主胜偏好
        if h_total > a_total + 0.4:
            # 主队明显占优
            prediction = "Home Win"
        elif a_total > h_total + 0.35:  # 客胜阈值更低，鼓励客胜预测
            # 客队明显占优
            prediction = "Away Win"
        else:
            # 势均力敌时综合判断
            # 1. 排名差距超过30，实力明显不同 - 很少平局
            # 2. 身价差距超过5亿，实力明显不同 - 很少平局
            # 3. 状态差距超过3分，状态明显不同 - 很少平局
            likely_draw = True

            if rank_gap >= 30:
                likely_draw = False
            if value_diff >= 5.0:
                likely_draw = False
            if form_diff >= 3.0:
                likely_draw = False

            # 东道主因素增加主队胜率
            if is_host_home and h_rank <= 15:
                prediction = "Home Win"
            elif is_host_away and a_rank <= 15:
                prediction = "Away Win"
            elif likely_draw and total_gap < 0.15:
                prediction = "Draw"
            elif a_total > h_total + 0.15:  # 客队稍优时优先预测客胜
                prediction = "Away Win"
            elif h_total > a_total + 0.2:
                prediction = "Home Win"
            elif not h_stronger and a_rank < h_rank:  # 客队排名更高
                prediction = "Away Win"
            elif h_stronger:
                prediction = "Home Win"
            else:
                prediction = "Away Win"

        # 修复: 动态计算平局概率，基于实际平局概率
        # 足球比赛中平局概率通常在20-30%之间
        total_gap = abs(h_total - a_total)
        if prediction == "Draw":
            draw_pct_base = 35.0  # 预测平局时也不要过高
        elif total_gap < 0.3:  # 实力接近
            draw_pct_base = 28.0
        elif total_gap < 0.6:  # 有一定差距
            draw_pct_base = 22.0
        else:  # 差距明显
            draw_pct_base = 15.0

        # 赔率平局概率调整
        try:
            from odds_analyzer import OddsAnalyzer
            draw_adjustment = OddsAnalyzer.get_draw_probability_adjustment(odds)
            draw_pct_base = draw_pct_base * draw_adjustment
            if draw_adjustment != 1.0:
                pass  # 可以添加日志
        except ImportError:
            pass

        remaining = 100 - draw_pct_base
        total = h_total + a_total
        if total > 0:
            h_share = h_total / total
        else:
            h_share = 0.5
        h_pct = round(remaining * h_share, 1)
        a_pct = round(remaining * (1 - h_share), 1)
        draw_pct = round(draw_pct_base, 1)

        # V2: 全局冷门概率调整 - 极端过热时直接调整最终概率
        try:
            from odds_analyzer import OddsAnalyzer
            upset_adjust = OddsAnalyzer.get_upset_probability_adjustment(odds)
            if sum(upset_adjust) != 0:
                h_pct = max(10, min(90, h_pct + upset_adjust[0]))
                draw_pct = max(5, min(50, draw_pct + upset_adjust[1]))
                a_pct = max(5, min(90, a_pct + upset_adjust[2]))
                # 重新归一化
                total_pct = h_pct + draw_pct + a_pct
                h_pct = round(h_pct / total_pct * 100, 1)
                draw_pct = round(draw_pct / total_pct * 100, 1)
                a_pct = round(a_pct / total_pct * 100, 1)
        except Exception:
            pass

        # V3: 85% 胜率硬上限 (借鉴 worldcup2026-prediction-skill)
        # 足球有偶然性，再悬殊也不应给出 >85% 的单边胜率
        h_pct, draw_pct, a_pct = cls._apply_winprob_cap(h_pct, draw_pct, a_pct, cap=85.0)

        # V4 (A1): Poisson 并行信号 - 仅供参考，不覆盖主 prediction
        # 赔率隐含 -> Poisson 进球模型 -> 1X2 概率。所有超参是先验默认值，不在样本上调参。
        poisson_view = None
        try:
            from poisson_model import predict_from_odds
            poisson_view = predict_from_odds(odds)
        except Exception:
            poisson_view = None

        # V5 (D2): 体彩 vs 主流偏差检测 - 体彩某项赔率 高于 主流时警告
        anomaly_view = None
        try:
            home_name = home_data.get("name", "")
            away_name = away_data.get("name", "")
            from sporttery_odds import get_match_had
            from odds_anomaly import detect_anomaly
            sporttery = get_match_had(home_name, away_name)
            if sporttery:
                anomaly_view = {"sporttery_odds": sporttery,
                                "market_odds": odds,
                                **detect_anomaly(sporttery, odds)}
        except Exception:
            anomaly_view = None

        return {
            "home_total": round(h_total, 2),
            "away_total": round(a_total, 2),
            "home_pct": h_pct,
            "away_pct": a_pct,
            "draw_pct": draw_pct,
            "prediction": prediction,
            "poisson": poisson_view,
            "anomaly": anomaly_view,
            "referee_impact": ref_impact_desc,
            "details": {
                "ranking": {"home": round(h_rank_score, 1), "away": round(a_rank_score, 1)},
                "value": {"home": round(h_value_score, 1), "away": round(a_value_score, 1)},
                "form": {"home": round(h_form_score, 1), "away": round(a_form_score, 1)},
                "player": {"home": round(h_player_score, 1), "away": round(a_player_score, 1)},
                "h2h": {"home": round(h_h2h_score, 1), "away": round(a_h2h_score, 1)},
                "venue": {"home": round(h_venue_score, 1), "away": round(a_venue_score, 1)},
                "weather": {"home": round(h_weather_score, 1), "away": round(a_weather_score, 1)},
                "odds": {"home": round(h_odds_score, 1), "away": round(a_odds_score, 1),
                          "home_analysis": h_odds_analysis, "away_analysis": a_odds_analysis},
                "capital": {"home": round(h_capital_score, 1), "away": round(a_capital_score, 1)},
                "rivalry": {"home": round(h_rivalry_score, 1), "away": round(a_rivalry_score, 1)},
                "referee": {"home": round(h_ref_score, 1), "away": round(a_ref_score, 1), "desc": ref_impact_desc},
            }
        }
