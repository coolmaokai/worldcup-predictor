from main import WorldCupPredictorApp
app = WorldCupPredictorApp.__new__(WorldCupPredictorApp)
app.scale = 1.5  # 150% DPI
print(f"Scale: {app.scale}")
print(f"Title: {app._mkfont('', 24, True)}")
print(f"Body:  {app._mkfont('', 12)}")
print(f"Mono:  {app._mkfont_mono('', 10, True)}")
print(f"Big:   {app._mkfont_mono('', 30, True)}")