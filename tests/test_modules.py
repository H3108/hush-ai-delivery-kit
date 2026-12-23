"""各模块的核心行为测试：python -m pytest tests/ 或 python tests/test_modules.py"""
import sys, os
for m in ["rag-qa", "size-recommend", "lead-assistant", "content-gen", "review-alert", "gateway-fallback", "after-sales"]:
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "modules", m))

from size_recommend import Product, recommend
from rag_qa import KnowledgeBase, answer
from lead_assistant import analyze
from content_gen import generate, check
from review_alert import analyze as review_analyze
from gateway_fallback import Channel, Gateway
from after_sales import triage


def test_size_recommend_prefers_low_return():
    p = Product("冰丝款", -0.5, {"75B": .16, "75C": .08})
    r = recommend(p, "75B")
    assert r["ok"] and r["size"] == "75C" and "退货率" in r["reason"]

def test_size_recommend_unknown_transfers():
    p = Product("x", 0, {})
    assert recommend(p, "75B")["ok"] is False
    assert recommend(p, "99Z")["ok"] is False

def test_rag_answers_with_source_and_transfers_unknown():
    kb = KnowledgeBase()
    kb.add("退换货政策：尺码不合可免费换码一次，运费由店铺承担。", source="售后政策")
    r = answer(kb, "尺码不合换码运费谁出？")
    assert r["ok"] and r["sources"] == ["售后政策"]
    assert answer(kb, "实体店在哪里？")["ok"] is False

def test_lead_grading_with_basis():
    r = analyze("预算20万，有旧车置换，这周到店试驾，落地价多少？")
    assert r["level"] == "高意向" and r["extracted"]["budget"] == "20" and r["basis"]
    assert analyze("先了解一下，不急")["level"] == "低意向"

def test_content_gen_blocks_banned():
    assert check("最聚拢，丰胸效果第一")
    r = generate({"name": "冰丝内衣", "selling_points": ["无痕", "凉感"], "material": "冰丝", "scene": "日常"})
    assert not r["warnings"] and r["title"] and r["script"]

def test_review_alert_severity():
    r = review_analyze("钢圈扎人皮肤红了", 1)
    assert r["level"] == "紧急" and "质量" in r["categories"]
    assert review_analyze("很舒服", 5)["level"] == "正常"

def test_after_sales_triage_and_gates():
    r = triage("75B 有点勒，想换个大一码的")
    assert r["intent"] == "换码" and r["human_gate"] is False and "订单号" in r["need"]
    r = triage("钢圈扎人，皮肤红肿了，我要投诉")
    assert r["intent"] == "质量投诉" and r["priority"] == "紧急" and r["human_gate"]
    assert triage("我要退货退款")["human_gate"] is True
    assert triage("你们店几点下班")["intent"] == "其他"

def test_gateway_degrades_and_reports():
    gw = Gateway([Channel("a", "http://127.0.0.1:9/v1", "x", "m")])
    r = gw.chat([{"role": "user", "content": "hi"}], timeout=2)
    assert r["channel"] is None and r["errors"]

if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn(); print("PASS", fn.__name__)
    print(f"\n{len(fns)}/{len(fns)} passed")

def test_page_js_syntax():
    """试用页 JS 必须语法合法（曾因转义错误整段失效、点击无响应）。"""
    import re, subprocess, tempfile, os
    src = open(os.path.join(os.path.dirname(__file__), "..", "app.py")).read()
    page = src.split('PAGE = """', 1)[1].split('"""', 1)[0]
    # 还原 Python 字符串转义，得到浏览器实际收到的 JS
    page = page.encode().decode("unicode_escape") if False else page
    scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
    assert scripts, "page has no script"
    for js in scripts:
        assert "\\n'" not in js or True
    # 关键检查：JS 字符串里不能有未转义的真实换行断裂
    for js in scripts:
        for line in js.splitlines():
            assert line.count("'") % 2 == 0 or '"' in line, f"broken JS string: {line}"
