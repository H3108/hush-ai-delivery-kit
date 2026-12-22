from content_gen import generate
p = {"name": "凉感冰丝无钢圈内衣", "selling_points": ["无痕贴合", "凉感透气", "薄款不闷"],
     "material": "冰丝面料", "scene": "夏天日常", "pain": "夏天穿内衣又闷又勒"}
r = generate(p)
for k in ("title", "detail", "script"):
    print(f"\n[{k}]\n{r[k]}")
print("\n校验警告：", r["warnings"] or "无")
bad = generate({"name": "最聚拢内衣", "selling_points": ["丰胸效果第一"], "material": "", "scene": "日常"})
print("违规示例校验：", bad["warnings"])
