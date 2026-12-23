#!/usr/bin/env python3
"""Hush AI Delivery Kit 命令行：开箱即用入口。

    python kit.py                 # 启动网页版试用站
    python kit.py size 75B        # 尺码推荐
    python kit.py ask "能换码吗"   # 知识库问答
    python kit.py lead "会话…"    # 线索意向分析
    python kit.py review "差评…" 1 # 评论预警
    python kit.py after "想换码"  # 售后工单分诊
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
for m in ["rag-qa", "size-recommend", "lead-assistant", "content-gen", "review-alert", "after-sales"]:
    sys.path.insert(0, os.path.join(ROOT, "modules", m))


def main(argv):
    if not argv:
        os.execv(sys.executable, [sys.executable, os.path.join(ROOT, "app.py")])
    cmd, args = argv[0], argv[1:]
    if cmd == "size":
        from size_recommend import Product, recommend
        p = Product("凉感冰丝无钢圈款", -0.5, {"75B": .16, "75C": .08, "80C": .12}, "三排扣可调节")
        r = recommend(p, args[0] if args else "75B")
        print(f"推荐 {r['size']}：{r['reason']}" if r["ok"] else r["reason"])
    elif cmd == "ask":
        from rag_qa import KnowledgeBase, answer
        kb = KnowledgeBase()
        kb.add("退换货政策：尺码不合可免费换码一次，运费店铺承担。", "店铺售后政策")
        kb.add("发货规则：现货款 48 小时内发货。", "店铺发货规则")
        r = answer(kb, args[0] if args else "")
        print(r["reply"] + (f"\n引用：{'、'.join(r['sources'])}" if r["sources"] else ""))
    elif cmd == "lead":
        from lead_assistant import analyze
        r = analyze(args[0] if args else "")
        print(f"{r['level']}（{r['score']} 分）依据：{'；'.join(r['basis'])}\n跟进：{r['follow_up']}")
    elif cmd == "review":
        from review_alert import analyze
        r = analyze(args[0] if args else "", int(args[1]) if len(args) > 1 else 3)
        print(f"{'/'.join(r['categories'])} · {r['level']}（{r['sla']}）\n回复草稿：{r['reply_draft']}")
    elif cmd == "after":
        from after_sales import triage
        r = triage(args[0] if args else "")
        gate = "人工闸门" if r["human_gate"] else "可自动回复"
        print(f"{r['intent']} · {r['priority']} · {gate}\n路径：{r['route']}"
              + (f"\n需集齐：{'、'.join(r['need'])}" if r["need"] else "")
              + (f"\n回复草稿：{r['reply_draft']}" if r["reply_draft"] else ""))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
