from main import WorldCupPredictorApp
app = WorldCupPredictorApp.__new__(WorldCupPredictorApp)

for dpi in [96, 120, 144, 168, 192]:
    app.scale = max(1.5, min(3.0, dpi / 72.0))
    title = app._mkfont("", 24, True)
    body = app._mkfont("", 12)
    big = app._mkfont_mono("", 30, True)
    print(f"DPI={dpi} scale={app.scale:.2f} => title={title[1]}pt body={body[1]}pt big_num={big[1]}pt")