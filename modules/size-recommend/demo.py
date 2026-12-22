"""演示：三款内衣 × 不同平时尺码的推荐结果。无需任何配置。"""
from size_recommend import Product, recommend

PRODUCTS = [
    Product("凉感冰丝无钢圈款", fit_offset=-0.5,
            return_rate={"70B": .18, "70C": .11, "75A": .22, "75B": .16, "75C": .08, "75D": .13, "80B": .19, "80C": .12},
            note="底围三排扣可调节，薄款无钢圈"),
    Product("聚拢调整型款", fit_offset=0.0,
            return_rate={"70B": .09, "70C": .14, "75B": .07, "75C": .12, "80B": .10, "80C": .15},
            note="追求聚拢效果选本款，杯型偏挺"),
    Product("大胸显小全罩杯款", fit_offset=0.5,
            return_rate={"75C": .15, "75D": .09, "80C": .13, "80D": .08, "85C": .12, "85D": .10},
            note="全罩杯承托，版型偏大"),
]

if __name__ == "__main__":
    for p in PRODUCTS:
        print(f"\n== {p.name} ==")
        for usual in ("70B", "75B", "75C", "80C"):
            r = recommend(p, usual)
            if r["ok"]:
                print(f"平时 {usual} → 推荐 {r['size']}（退货率约 {r['return_rate']:.0%}）{r['reason']}")
            else:
                print(f"平时 {usual} → {r['reason']}")
