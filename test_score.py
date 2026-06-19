from score_analyzer import ScoreAnalyzer
from football_data import FootballDataFetcher
from main import WorldCupPredictorApp

a = ScoreAnalyzer()
f = FootballDataFetcher()
app = WorldCupPredictorApp.__new__(WorldCupPredictorApp)

tests = [
    ("Brazil", "Cape Verde", "悬殊"),
    ("France", "Egypt", "较大"),
    ("Spain", "Morocco", "中等"),
    ("Sweden", "Tunisia", "接近"),
    ("Netherlands", "Japan", "接近2"),
    ("Iran", "New Zealand", "中等2"),
    ("Germany", "Curacao", "极悬殊"),
    ("Mexico", "South Africa", "中等3"),
    ("United States", "Paraguay", "中等4"),
    ("Australia", "Türkiye", "接近3"),
]
for h, aw, desc in tests:
    hd = f.get_team_details(h)
    ad = f.get_team_details(aw)
    o = f.get_odds(home=h, away=aw)
    r = a.comprehensive_score(hd, ad, [], {"weather":"晴朗","temperature":25,"humidity":50}, o, "")
    sc = app._predict_score(r, {"home_data": hd, "away_data": ad, "odds": o})
    print(f"{h:15s} vs {aw:15s} ({desc:6s}): {r['prediction']} {sc:12s} | home={r['home_pct']}% away={r['away_pct']}%")
