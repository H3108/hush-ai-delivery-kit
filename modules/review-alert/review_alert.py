"""评论分析与差评预警：分类 → 严重度 → 回复建议。

内衣类目差评分类：尺码/质量/色差/物流/服务。严重度决定响应时限；
回复建议只生成草稿，发送需人工确认。
"""
CATEGORIES = {
    "尺码": ["偏大", "偏小", "不合身", "勒", "压杯", "空杯", "尺码"],
    "质量": ["钢圈", "扎", "开线", "起球", "肩带滑", "断", "质量"],
    "色差": ["色差", "颜色不一样", "图片不符"],
    "物流": ["快递", "发货", "物流", "还没到"],
    "服务": ["客服", "态度", "不回复", "退款慢"],
}
SEVERE = ["扎", "过敏", "红肿", "断", "投诉"]


def analyze(review: str, rating: int) -> dict:
    cats = [c for c, words in CATEGORIES.items() if any(w in review for w in words)]
    severe = any(w in review for w in SEVERE) or rating <= 2
    level = "紧急" if severe and rating <= 3 else "关注" if rating <= 3 else "正常"
    reply = {
        "尺码": "非常抱歉尺码不合适，我们支持免费换码一次，运费由店铺承担，私信我们帮您处理。",
        "质量": "非常抱歉给您带来不好的体验，这属于质量问题，可直接申请退换，运费我们承担。",
        "色差": "抱歉实物与图片有色差，我们已反馈拍摄团队优化，您可申请退换。",
        "物流": "抱歉物流延迟，我们已帮您催件并跟进到签收。",
        "服务": "抱歉服务没跟上，已升级专人处理，私信我们立即解决。",
    }.get(cats[0] if cats else "", "感谢反馈，我们已记录并跟进处理。")
    return {"categories": cats or ["其他"], "level": level,
            "sla": "1 小时内响应" if level == "紧急" else "24 小时内响应",
            "reply_draft": reply}
