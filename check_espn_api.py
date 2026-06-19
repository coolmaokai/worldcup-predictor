#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""检查ESPN API实际返回的数据字段"""
import requests
import json
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

resp = requests.get(
    "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/scoreboard",
    params={"dates": "20260601-20260720"},
    timeout=10
)
data = resp.json()
events = data.get("events", [])

if events:
    e = events[0]
    if e.get("competitions"):
        comp = e["competitions"][0]
        print("=== scoreboard competition 字段keys ===")
        print(list(comp.keys()))

        if "officials" in comp:
            print("\n找到 officials!")
            print(json.dumps(comp["officials"], indent=2, ensure_ascii=False))
        else:
            print("\nscoreboard 中没有 officials 字段")

        # 尝试 summary endpoint
        match_id = e["id"]
        print(f"\n=== 尝试 summary endpoint (match_id={match_id}) ===")
        try:
            r2 = requests.get(
                f"https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/summary?event={match_id}",
                timeout=10
            )
            d2 = r2.json()
            print("Summary 顶层字段:", list(d2.keys()))

            if "header" in d2:
                hdr = d2["header"]
                comps = hdr.get("competitions", [])
                if comps:
                    print("\nheader competition 字段keys:", list(comps[0].keys()))
                    if "officials" in comps[0]:
                        print("\n[!] header中找到裁判信息!")
                        print(json.dumps(comps[0]["officials"], indent=2, ensure_ascii=False))

            if "officials" in d2:
                print("\n[!] 顶层officials:")
                print(json.dumps(d2["officials"], indent=2, ensure_ascii=False))

            # 全部内容写入文件以便分析
            with open("espn_summary_debug.json", "w", encoding="utf-8") as f:
                json.dump(d2, f, indent=2, ensure_ascii=False)
            print("\n完整summary已保存到 espn_summary_debug.json")
        except Exception as ex:
            print(f"Summary endpoint失败: {ex}")
