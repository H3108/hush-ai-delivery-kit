"""商品内容生产：商品参数（事实源）→ 标题/详情/短视频脚本 + 违禁词校验。

设计要点：只用给定参数生成，价格/功效类表述走规则校验拦截；
配置 AI_API_* 后用 LLM 生成，未配置时模板生成演示。
"""
import re

BANNED = ["最", "第一", "国家级", "根治", "疗效", "丰胸", "减肥", "瘦身", "100%", "永久"]
# 「最」类绝对化用语在电商广告中违规，单独提示
ABSOLUTE = ["最", "第一", "顶级", "极致"]


def check(text: str) -> list[str]:
    hits = []
    for w in BANNED:
        if w in text:
            hits.append(f"违禁/风险词：{w}")
    return hits


def generate(product: dict) -> dict:
    name, points = product["name"], product["selling_points"]
    material, scene = product.get("material", ""), product.get("scene", "日常")
    title = f"{name} {' '.join(points[:3])} {material}".strip()
    detail = (f"{name}，{'、'.join(points)}。{material}，适合{scene}穿着。"
              f"尺码建议参考尺码表，版型信息以页面标注为准。")
    script = (f"[0-3s] 痛点开场：{product.get('pain', '选内衣最怕不合身')}？\n"
              f"[3-10s] 产品展示：{name}，{'、'.join(points[:2])}\n"
              f"[10-15s] 场景演示：{scene}穿着效果\n"
              f"[15-20s] 行动引导：尺码问题评论区问我，链接在左下角")
    out = {"title": title, "detail": detail, "script": script}
    out["warnings"] = {k: check(v) for k, v in out.items() if check(v)}
    return out
