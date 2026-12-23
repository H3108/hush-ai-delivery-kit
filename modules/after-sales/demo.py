from after_sales import triage

for msg in ["75B 有点勒，想换个大一码的",
            "钢圈扎人，皮肤都红肿了，我要投诉",
            "快递三天了还没到，帮我催一下",
            "我要退货退款，不想要了",
            "帮我开一下发票，公司报销用",
            "你们店几点下班"]:
    r = triage(msg)
    gate = "人工闸门" if r["human_gate"] else "可自动回复"
    print(f"\n「{msg}」→ {r['intent']} · {r['priority']} · {gate}")
    print(f"路径：{r['route']}")
    if r["need"]:
        print(f"需集齐：{'、'.join(r['need'])}")
    if r["reply_draft"]:
        print(f"回复草稿：{r['reply_draft']}")
