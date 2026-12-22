from review_alert import analyze
for text, rating in [("钢圈扎人，穿一天皮肤都红了", 1),
                     ("尺码偏小，75B 勒得慌", 3),
                     ("发货太慢了，等了一周", 2),
                     ("很舒服，会回购", 5)]:
    r = analyze(text, rating)
    print(f"\n{rating}星「{text}」→ {r['categories']} {r['level']}（{r['sla']}）\n回复草稿：{r['reply_draft']}")
