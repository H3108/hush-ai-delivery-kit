"""销售线索助手：从客户会话提取结构化需求、意向分级、生成跟进建议。

规则引擎开箱可跑（意向信号可解释，不黑盒）；配置 AI_API_* 后可用 LLM
增强提取。设计要点：意向分级必须给出依据，销售顾问能复核；报价与承诺
类动作只生成建议，不自动发送。
"""
import re

SIGNALS = {
    "high": ["试驾", "到店", "报价", "落地价", "分期", "置换", "什么时候能提车", "订车"],
    "medium": ["多少钱", "优惠", "配置", "油耗", "空间", "颜色", "现车"],
    "low": ["看看", "了解一下", "再说", "不急"],
}
FIELDS = {
    "budget": r"(\d{1,3})\s*万",
    "model": r"(SUV|轿车|MPV|新能源|混动|纯电)",
    "timeline": r"(这周|本月|下个月|年底|春节前)",
    "trade_in": r"(置换|旧车|二手车抵)",
}


def analyze(conversation: str) -> dict:
    hits = {level: [w for w in words if w in conversation]
            for level, words in SIGNALS.items()}
    if hits["high"]:
        level, score = "高意向", 80 + min(20, len(hits["high"]) * 5)
    elif hits["medium"]:
        level, score = "中意向", 50 + min(25, len(hits["medium"]) * 5)
    else:
        level, score = "低意向", 25
    extracted = {}
    for field, pattern in FIELDS.items():
        m = re.search(pattern, conversation)
        if m:
            extracted[field] = m.group(1)
    key = {"高意向": "high", "中意向": "medium", "低意向": "low"}[level]
    basis = [f"命中{level}信号：{'、'.join(hits[key])}"] if hits[key] else ["无明确购买信号"]
    if extracted.get("budget"):
        basis.append(f"提及预算 {extracted['budget']} 万")
    if extracted.get("trade_in"):
        basis.append("有置换需求")
    follow = {
        "高意向": "24 小时内电话跟进：确认到店/试驾时间，准备报价单与置换评估（报价需人工确认后发送）",
        "中意向": "48 小时内企微跟进：发送配置对比与金融方案，邀约到店体验",
        "低意向": "进入培育池：每周推送车型资讯与活动，不频繁打扰",
    }[level]
    return {"level": level, "score": score, "basis": basis,
            "extracted": extracted, "follow_up": follow}
