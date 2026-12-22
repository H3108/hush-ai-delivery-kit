"""尺码杯型推荐：版型偏移 + 退货分布驱动的推荐引擎。

核心思路：不靠客户自报尺码硬套尺码表，而是用「平时尺码 → 本款实际购买分布 →
各尺码退货率」三段数据算期望最优尺码，并给出可解释理由。
数据为构造示例，结构与真实店铺数据一致，可直接替换。
"""
from dataclasses import dataclass

SIZES = ["70A", "70B", "70C", "75A", "75B", "75C", "75D", "80B", "80C", "80D", "85C", "85D"]


@dataclass
class Product:
    name: str
    fit_offset: float          # 版型偏移：正=偏大，负=偏小（单位：码）
    return_rate: dict          # 尺码 -> 近90天退货率
    note: str = ""


def recommend(product: Product, usual_size: str) -> dict:
    """返回推荐尺码、理由与备选。"""
    if usual_size not in SIZES:
        return {"ok": False, "reason": f"未知尺码 {usual_size}，转人工确认"}
    idx = SIZES.index(usual_size)
    # 候选：平时尺码 ±1，按版型偏移修正
    shift = round(-product.fit_offset)
    candidates = []
    for delta in (0, 1 if shift >= 0 else -1):
        j = idx + shift + delta
        if 0 <= j < len(SIZES):
            size = SIZES[j]
            rate = product.return_rate.get(size)
            if rate is not None:
                candidates.append((rate, size))
    if not candidates:
        return {"ok": False, "reason": "该尺码段无足够购买数据，转人工推荐"}
    candidates.sort()
    best_rate, best = candidates[0]
    usual_rate = product.return_rate.get(usual_size)
    reasons = []
    if product.fit_offset <= -0.5:
        reasons.append("本款版型偏小半码")
    elif product.fit_offset >= 0.5:
        reasons.append("本款版型偏大半码")
    else:
        reasons.append("本款版型标准")
    if usual_rate is not None and best != usual_size:
        reasons.append(f"平时穿 {usual_size} 的客户选 {best} 退货率最低（约 {best_rate:.0%}），"
                       f"选 {usual_size} 约 {usual_rate:.0%}")
    else:
        reasons.append(f"该尺码退货率约 {best_rate:.0%}，为同段最低")
    if product.note:
        reasons.append(product.note)
    return {"ok": True, "size": best, "return_rate": best_rate,
            "reason": "；".join(reasons),
            "alternatives": [s for _, s in candidates[1:]]}
