"""演示：三段客户会话的意向分级与跟进建议。无需配置即可跑。"""
from lead_assistant import analyze

CASES = [
    "你好，这款SUV落地价多少？我预算20万左右，有辆旧车想置换，这周能到店试驾吗？",
    "这车油耗怎么样，空间大吗？最近有什么优惠？",
    "先了解一下，不急，年底再说吧。",
]

if __name__ == "__main__":
    for c in CASES:
        r = analyze(c)
        print(f"\n客户：{c}")
        print(f"意向：{r['level']}（{r['score']} 分）依据：{'；'.join(r['basis'])}")
        print(f"提取：{r['extracted']}\n跟进：{r['follow_up']}")
