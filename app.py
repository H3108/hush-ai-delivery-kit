"""Hush AI Delivery Kit 网页版：一个命令启动，浏览器里直接用六个模块。

    python app.py            # 打开 http://127.0.0.1:8765

零依赖（标准库 http.server）。模块逻辑与 modules/ 完全一致，
这里只是把它们接上 HTTP 接口和页面。
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
for m in ["rag-qa", "size-recommend", "lead-assistant", "content-gen", "review-alert"]:
    sys.path.insert(0, os.path.join(ROOT, "modules", m))

from size_recommend import Product, recommend
from rag_qa import KnowledgeBase, answer as rag_answer
from lead_assistant import analyze as lead_analyze
from content_gen import generate
from review_alert import analyze as review_analyze

KB = KnowledgeBase()
KB.add("凉感冰丝无钢圈款：版型偏小半码，底围三排扣可调节，薄款无钢圈。面料为凉感冰丝，敏感肌可穿。", "商品详情·冰丝款")
KB.add("退换货政策：贴身衣物不影响二次销售支持 7 天无理由退换；尺码不合可免费换码一次，运费店铺承担。", "店铺售后政策")
KB.add("发货规则：现货款 48 小时内发货，未发货可修改地址。", "店铺发货规则")
PRODUCT = Product("凉感冰丝无钢圈款", -0.5,
                  {"70B": .18, "70C": .11, "75B": .16, "75C": .08, "80B": .19, "80C": .12},
                  "底围三排扣可调节，薄款无钢圈")


def handle(path, data):
    if path == "/api/size":
        return recommend(PRODUCT, data.get("usual_size", "75B"))
    if path == "/api/rag":
        return rag_answer(KB, data.get("question", ""))
    if path == "/api/lead":
        return lead_analyze(data.get("conversation", ""))
    if path == "/api/content":
        return generate({"name": data.get("name", "凉感冰丝无钢圈内衣"),
                         "selling_points": [s for s in data.get("points", "无痕贴合,凉感透气").replace("，", ",").split(",") if s],
                         "material": data.get("material", "冰丝面料"),
                         "scene": data.get("scene", "夏天日常")})
    if path == "/api/review":
        return review_analyze(data.get("review", ""), int(data.get("rating", 3)))
    return {"ok": False, "reason": "unknown endpoint"}


PAGE = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hush AI Delivery Kit · 在线试用</title>
<style>
body{font-family:-apple-system,"PingFang SC",sans-serif;background:#fbfbfc;color:#12161d;margin:0}
.wrap{max-width:860px;margin:0 auto;padding:36px 20px 64px}
h1{font-size:30px;margin:0 0 6px}.sub{color:#5c6675;margin:0 0 28px;line-height:1.7}
.card{background:#fff;border:1px solid #e6e9ee;border-radius:18px;padding:24px;margin:0 0 16px}
.card h2{font-size:18px;margin:0 0 4px}.card p{color:#5c6675;font-size:14px;margin:0 0 14px;line-height:1.7}
input,textarea,select{width:100%;box-sizing:border-box;border:1px solid #d8dee7;border-radius:10px;padding:10px 12px;font-size:14px;margin:0 0 10px;font-family:inherit}
button{background:#0b63e5;color:#fff;border:0;border-radius:999px;padding:10px 22px;font-weight:700;cursor:pointer}
.out{background:#f7f9fc;border-radius:12px;padding:14px 16px;font-size:14px;line-height:1.8;white-space:pre-wrap;margin-top:12px;display:none}
</style></head><body><div class="wrap">
<p style="letter-spacing:.18em;font-size:12px;color:#0b63e5;font-weight:700;margin:0 0 10px">OPEN SOURCE · MIT · 零依赖</p>
<h1>企业 AI 落地，<span style="color:#0b63e5">先摸到实物</span></h1>
<p class="sub">六个可运行模块，源自汽车与电商两套行业落地方案。每个模块解决一个真实业务问题：带引用、能转人工、写操作留人工闸门。下面五个可直接试用，网关容灾模块见仓库。</p>
<div style="display:flex;gap:10px;flex-wrap:wrap;margin:0 0 28px">
<a href="https://github.com/H3108/hush-ai-delivery-kit" style="background:#12161d;color:#fff;text-decoration:none;border-radius:999px;padding:10px 20px;font-weight:700;font-size:14px">GitHub 仓库</a>
<a href="https://hush7.online/case/ecommerce-ai" style="border:1px solid #d8dee7;color:#12161d;text-decoration:none;border-radius:999px;padding:10px 20px;font-weight:700;font-size:14px">电商方案</a>
<a href="https://hush7.online/case/auto-ai-delivery" style="border:1px solid #d8dee7;color:#12161d;text-decoration:none;border-radius:999px;padding:10px 20px;font-weight:700;font-size:14px">汽车方案</a>
<a href="https://hush7.online/case/automation" style="border:1px solid #d8dee7;color:#12161d;text-decoration:none;border-radius:999px;padding:10px 20px;font-weight:700;font-size:14px">自动化案例</a>
</div>

<div class="card"><h2>尺码推荐 size-recommend</h2><p>平时尺码 + 版型偏移 + 退货分布 → 最优尺码与理由。</p>
<select id="size"><option>70B</option><option selected>75B</option><option>75C</option><option>80C</option></select>
<button onclick="run('/api/size',{usual_size:val('size')},'o1')">推荐</button><div class="out" id="o1"></div></div>

<div class="card"><h2>知识库问答 rag-qa</h2><p>带引用回答，答不上来转人工，禁止编造。</p>
<input id="q" value="尺码不合可以换吗？运费谁出？">
<button onclick="run('/api/rag',{question:val('q')},'o2')">提问</button><div class="out" id="o2"></div></div>

<div class="card"><h2>销售线索助手 lead-assistant</h2><p>会话提取 + 意向分级（带依据）+ 跟进建议。</p>
<textarea id="lead" rows="2">预算20万左右，有辆旧车想置换，这周能到店试驾吗？落地价多少？</textarea>
<button onclick="run('/api/lead',{conversation:val('lead')},'o3')">分析</button><div class="out" id="o3"></div></div>

<div class="card"><h2>商品内容生成 content-gen</h2><p>参数生成标题/详情/脚本，违禁词自动校验。</p>
<input id="cname" value="凉感冰丝无钢圈内衣"><input id="cpoints" value="无痕贴合,凉感透气,薄款不闷">
<button onclick="run('/api/content',{name:val('cname'),points:val('cpoints')},'o4')">生成</button><div class="out" id="o4"></div></div>

<div class="card"><h2>评论预警 review-alert</h2><p>差评分类 + 严重度 + 回复草稿。</p>
<input id="rev" value="钢圈扎人，穿一天皮肤都红了">
<select id="rating"><option>1</option><option>2</option><option>3</option><option>5</option></select>
<button onclick="run('/api/review',{review:val('rev'),rating:val('rating')},'o5')">分析</button><div class="out" id="o5"></div></div>

<div class="card"><h2>模块图鉴</h2><p>每个模块三种拿法：在线试、下载代码、装为 Skill。</p>
<div id="gallery" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px"></div></div>
<script>
var MODS=[
 ["rag-qa","知识库问答","带引用回答，答不上来转人工"],
 ["size-recommend","尺码推荐","版型+退货分布算最优尺码"],
 ["lead-assistant","销售线索助手","意向分级带依据"],
 ["content-gen","内容生成","标题/详情/脚本+违禁词校验"],
 ["review-alert","评论预警","差评分类与回复草稿"],
 ["gateway-fallback","网关容灾","探活评分自动切换"]];
document.getElementById('gallery').innerHTML=MODS.map(function(m){
 return '<div style="border:1px solid #e6e9ee;border-radius:14px;padding:16px">'
 +'<b>'+m[1]+'</b><div style="color:#8a94a6;font-size:12px;margin:2px 0 8px">'+m[0]+'</div>'
 +'<p style="margin:0 0 12px">'+m[2]+'</p>'
 +'<div style="display:flex;gap:8px;flex-wrap:wrap;font-size:13px;font-weight:700">'
 +'<a href="https://github.com/H3108/hush-ai-delivery-kit/tree/main/modules/'+m[0]+'" style="color:#0b63e5;text-decoration:none">看代码</a>'
 +'<a href="https://github.com/H3108/hush-ai-delivery-kit/archive/refs/heads/main.zip" style="color:#0b63e5;text-decoration:none">下载</a>'
 +'<a href="https://github.com/H3108/hush-ai-delivery-kit/tree/main/skills/'+m[0]+'" style="color:#0b63e5;text-decoration:none">装 Skill</a>'
 +'</div></div>'}).join('');
</script>
<div class="card"><h2>设计原则</h2>
<p>先验证价值再增加自动化 · 写操作人工确认 · 回答带引用、答不上来转人工 · 核心能力与客户系统解耦，接入成本在适配层 · 演示数据为构造示例，结构真实可替换。</p>
<p>本地运行：<code>git clone</code> 后 <code>python app.py</code>，零依赖。每个模块也可作为 Agent Skill 加载，或通过 n8n 模板接入。</p></div>
</div>
<script>
function val(id){return document.getElementById(id).value}
async function run(path,data,out){
 const el=document.getElementById(out);el.style.display='block';el.textContent='处理中…';
 const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 el.textContent=JSON.stringify(await r.json(),null,2);
}
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGE.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length) or b"{}")
        body = json.dumps(handle(self.path, data), ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8765"))
    print(f"Hush AI Delivery Kit 已启动：http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
