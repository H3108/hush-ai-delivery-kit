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
for m in ["rag-qa", "size-recommend", "lead-assistant", "content-gen", "review-alert", "after-sales"]:
    sys.path.insert(0, os.path.join(ROOT, "modules", m))

from size_recommend import Product, recommend
from rag_qa import KnowledgeBase, answer as rag_answer
from lead_assistant import analyze as lead_analyze
from content_gen import generate
from review_alert import analyze as review_analyze
from after_sales import triage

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
    if path == "/api/after":
        return triage(data.get("message", ""))
    if path == "/api/review":
        return review_analyze(data.get("review", ""), int(data.get("rating", 3)))
    return {"ok": False, "reason": "unknown endpoint"}


PAGE = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hush AI Delivery Kit · 企业 AI 落地模块集</title>
<meta name="description" content="把行业方案里可执行的部分抽成开源模块：在线试用、下载代码、装为 Agent Skill。">
<style>
:root{--blue:#0b63e5;--ink:#12161d;--mut:#5c6675;--line:#e6e9ee}
*{box-sizing:border-box}
body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#fbfbfc;color:var(--ink);margin:0}
.nav{position:sticky;top:0;background:rgba(251,251,252,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);z-index:10}
.nav-in{max-width:1080px;margin:0 auto;padding:14px 20px;display:flex;justify-content:space-between;align-items:center}
.nav b{font-size:15px}.nav a{color:var(--mut);text-decoration:none;font-size:14px;margin-left:20px}
.nav a.gh{background:var(--ink);color:#fff;border-radius:999px;padding:8px 16px;font-weight:700}
.wrap{max-width:1080px;margin:0 auto;padding:56px 20px 72px}
.eyebrow{letter-spacing:.18em;font-size:12px;color:var(--blue);font-weight:700;margin:0 0 14px}
h1{font-size:46px;letter-spacing:-.025em;line-height:1.18;margin:0 0 16px}
h1 .hl{color:var(--blue)}
.sub{color:var(--mut);line-height:1.85;font-size:16px;max-width:720px;margin:0 0 28px}
.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:0 0 44px}
.metric{background:#fff;border:1px solid var(--line);border-radius:18px;padding:20px;text-align:center}
.metric strong{display:block;font-size:26px;color:var(--blue)}
.metric span{color:var(--mut);font-size:13px}
h2.sec{scroll-margin-top:76px;font-size:26px;letter-spacing:-.01em;margin:44px 0 6px}
p.lede{color:var(--mut);line-height:1.85;margin:0 0 20px;max-width:760px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}
.mod{background:#fff;border:1px solid var(--line);border-radius:20px;padding:24px;display:flex;flex-direction:column}
.mod .tag{align-self:flex-start;background:#eaf2fe;color:#0b4fa8;border-radius:999px;padding:4px 12px;font-size:12px;font-weight:700;margin-bottom:12px}
.mod h3{font-size:19px;margin:0 0 4px}
.mod .en{color:#8a94a6;font-size:12px;margin:0 0 12px}
.mod .pain{color:#3d4654;font-size:14px;line-height:1.75;margin:0 0 10px}
.mod .val{background:#f7f9fc;border-radius:12px;padding:12px 14px;font-size:13px;line-height:1.75;color:#3d4654;margin:0 0 16px}
.mod .val b{color:var(--blue)}
.mod .acts{margin-top:auto;display:flex;gap:14px;font-size:13px;font-weight:700}
.mod .acts a{color:var(--blue);text-decoration:none}
.flow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:14px 0}
.step{background:#eaf2fe;color:#0b4fa8;border-radius:999px;padding:7px 14px;font-size:13px;font-weight:600}
.arr{color:#b6c0cf}
.card{scroll-margin-top:76px;background:#fff;border:1px solid var(--line);border-radius:20px;padding:26px;margin:0 0 16px}
.card h3{margin:0 0 4px;font-size:17px}
.card p{color:var(--mut);font-size:14px;margin:0 0 14px;line-height:1.75}
input,textarea,select{width:100%;border:1px solid #d8dee7;border-radius:10px;padding:10px 12px;font-size:14px;margin:0 0 10px;font-family:inherit;background:#fff}
button{background:var(--blue);color:#fff;border:0;border-radius:999px;padding:10px 22px;font-weight:700;cursor:pointer}
.chat{border:1px solid var(--line);border-radius:16px;overflow:hidden}
.chat-head{background:var(--ink);color:#fff;padding:12px 18px;font-weight:700;font-size:14px;display:flex;justify-content:space-between}
.chat-body{background:#f7f9fc;padding:18px;min-height:260px;display:flex;flex-direction:column;gap:10px}
.msg{max-width:82%;padding:10px 14px;border-radius:16px;font-size:14px;line-height:1.75;white-space:pre-wrap}
.msg.me{align-self:flex-end;background:var(--blue);color:#fff;border-bottom-right-radius:4px}
.msg.bot{align-self:flex-start;background:#fff;border:1px solid var(--line);border-bottom-left-radius:4px}
.msg .src{display:block;margin-top:6px;color:#8a94a6;font-size:12px}
.chips{display:flex;gap:8px;flex-wrap:wrap;padding:12px 18px;background:#fff;border-top:1px solid var(--line)}
.chips button{background:#eaf2fe;color:#0b4fa8;padding:7px 14px;font-size:13px}
.chat-input{display:flex;gap:10px;padding:12px 18px;background:#fff;border-top:1px solid var(--line)}
.chat-input input{margin:0;flex:1}
.out{background:#12161d;color:#d7e3f4;border-radius:12px;padding:14px 16px;font-size:13px;line-height:1.8;white-space:pre-wrap;margin-top:12px;display:none;font-family:ui-monospace,Menlo,monospace}
.principles{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.pri{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px}
.pri b{display:block;margin-bottom:6px}
.pri p{color:var(--mut);font-size:14px;line-height:1.75;margin:0}
footer{color:#8a94a6;font-size:13px;text-align:center;padding:28px 20px;border-top:1px solid var(--line)}

/* polish */
body{font-size:15.5px;-webkit-font-smoothing:antialiased}
.metric,.mod,.card,.pri{box-shadow:0 1px 2px rgba(18,22,29,.04),0 8px 24px -12px rgba(18,22,29,.08)}
.mod{transition:transform .18s ease,box-shadow .18s ease}
.mod:hover{transform:translateY(-3px);box-shadow:0 2px 4px rgba(18,22,29,.05),0 16px 32px -12px rgba(11,99,229,.18)}
.mod .acts a{padding:4px 0;border-bottom:2px solid transparent;transition:border-color .15s}
.mod .acts a:hover{border-color:var(--blue)}
button{transition:filter .15s,transform .1s}
button:hover{filter:brightness(1.08)}
button:active{transform:scale(.98)}
input,textarea,select{transition:border-color .15s,box-shadow .15s}
input:focus,textarea:focus,select:focus{outline:none;border-color:var(--blue);box-shadow:0 0 0 3px rgba(11,99,229,.15)}
.nav a:hover{color:var(--blue)}
.chat{box-shadow:0 12px 32px -16px rgba(18,22,29,.25)}
.msg.bot{box-shadow:0 1px 2px rgba(18,22,29,.05)}
h1{text-wrap:balance}
.sec,.lede{text-wrap:pretty}
@media(max-width:760px){.metrics{grid-template-columns:repeat(2,1fr)}h1{font-size:34px}.nav-in{padding:12px 16px}.nav b{font-size:14px;white-space:nowrap}.nav a{margin-left:14px;font-size:13px;white-space:nowrap}.wrap{padding:36px 16px 56px}}
</style></head><body>
<div class="nav"><div class="nav-in"><b>Hush AI Delivery Kit</b><div><a href="#modules">模块</a><a href="#try">在线试用</a><a href="#method">设计原则</a></div></div></div>
<div class="wrap">
<p class="eyebrow">OPEN SOURCE · MIT · 零依赖</p>
<h1>企业 AI 落地，<br><span class="hl">先摸到实物，再谈方案</span></h1>
<p class="sub">把行业方案里可执行的部分抽成开源模块：每个模块解决一个真实业务问题，写清用在哪、省什么、怎么兜底。在线试用、下载代码、装为 Agent Skill，三种拿法。</p>
<div class="metrics">
<div class="metric"><strong>在线试用</strong><span>不装任何东西，浏览器直接试</span></div>
<div class="metric"><strong>零依赖</strong><span>标准库实现，克隆即跑</span></div>
<div class="metric"><strong>带测试</strong><span>核心行为测试 + CI 每次验证</span></div>
<div class="metric"><strong>可扩充</strong><span>新场景以模块/配方持续加入</span></div>
</div>

<h2 class="sec" id="modules">模块图鉴</h2>
<p class="lede">每个模块标注应用场景与实际价值。演示数据为构造示例，结构真实，可替换为企业自有数据。</p>
<div class="grid" id="gallery"></div>

<h2 class="sec">一条自动化流长什么样</h2>
<p class="lede">以电商智能客服为例：模块不是孤岛，串起来就是完整流程。</p>
<div class="card">
<div class="flow"><span class="step">客户提问</span><span class="arr">→</span><span class="step">rag-qa 查知识库</span><span class="arr">→</span><span class="step">size-recommend 推荐尺码</span><span class="arr">→</span><span class="step">带引用回复</span><span class="arr">→</span><span class="step">答不上来转人工</span><span class="arr">→</span><span class="step">未答问题周报回灌知识库</span></div>
<p style="margin:0">核心能力与店铺系统之间隔一层适配器（REST / CSV / Webhook / n8n 可选），接入成本在适配层，不动核心模块。价格、退款、承诺类动作一律人工确认。</p>
</div>

<h2 class="sec" id="try">在线试用</h2>
<p class="lede">与开源仓库同一份逻辑，输入即可看到结构化输出。</p>
<div class="card" id="try-chat"><h3>智能客服（rag-qa + size-recommend）</h3><p>电商方案的真实形态：知识问答与尺码推荐在同一对话里，答不上来转人工。</p>
<div class="chat">
<div class="chat-head"><span>店铺智能客服</span><span style="color:#7ee2a8">● 在线</span></div>
<div class="chat-body" id="chatBody"><div class="msg bot">您好，我是店铺智能客服。尺码、面料、退换货都可以问我，答不上来的我会帮您转人工。</div></div>
<div class="chips">
<button onclick="askChat('我平时穿75B，这款选什么码？')">我平时穿75B选什么码</button>
<button onclick="askChat('尺码不合可以换吗？运费谁出？')">换码政策</button>
<button onclick="askChat('冰丝款版型偏大还是偏小？')">版型问题</button>
<button onclick="askChat('你们店有实体店吗？在哪里？')">答不上来→转人工</button>
</div>
<div class="chat-input"><input id="chatIn" placeholder="输入您的问题…" onkeydown="if(event.key==='Enter')sendChat()"><button onclick="sendChat()">发送</button></div>
</div></div>
<div class="card" id="try-lead"><h3>销售线索助手</h3><p>会话提取 + 意向分级（带依据）+ 跟进建议。</p>
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px">
<button style="background:#eaf2fe;color:#0b4fa8" onclick="preset('lead','预算20万，有旧车置换，这周到店试驾，落地价多少？',document.getElementById('b3'))">高意向客户</button>
<button style="background:#eaf2fe;color:#0b4fa8" onclick="preset('lead','这车油耗怎么样，空间大吗？最近有什么优惠？',document.getElementById('b3'))">中意向客户</button>
<button style="background:#eaf2fe;color:#0b4fa8" onclick="preset('lead','先了解一下，不急，年底再说吧。',document.getElementById('b3'))">低意向客户</button></div>
<textarea id="lead" rows="2">预算20万左右，有辆旧车想置换，这周能到店试驾吗？落地价多少？</textarea>
<button id="b3" onclick="run('api/lead',{conversation:val('lead')},'o3')">分析</button><div class="out" id="o3"></div></div>
<div class="card" id="try-content"><h3>商品内容生成</h3><p>参数生成标题/详情/脚本，违禁词自动校验。</p>
<input id="cname" value="凉感冰丝无钢圈内衣"><input id="cpoints" value="无痕贴合,凉感透气,薄款不闷">
<button onclick="run('api/content',{name:val('cname'),points:val('cpoints')},'o4')">生成</button><div class="out" id="o4"></div></div>
<div class="card" id="try-review"><h3>评论预警</h3><p>差评分类 + 严重度分级 + 回复草稿。</p>
<input id="rev" value="钢圈扎人，穿一天皮肤都红了">
<select id="rating"><option>1</option><option>2</option><option>3</option><option>5</option></select>
<button onclick="run('api/review',{review:val('rev'),rating:val('rating')},'o5')">分析</button><div class="out" id="o5"></div></div>

<div class="card" id="try-after"><h3>售后工单分诊</h3><p>意图识别 + 升级风险 + 处理路径，退款/投诉过人工闸门。</p>
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px">
<button style="background:#eaf2fe;color:#0b4fa8" onclick="preset('after','75B 有点勒，想换个大一码的',document.getElementById('b6'))">想换码</button>
<button style="background:#eaf2fe;color:#0b4fa8" onclick="preset('after','钢圈扎人，皮肤都红肿了，我要投诉',document.getElementById('b6'))">质量投诉</button>
<button style="background:#eaf2fe;color:#0b4fa8" onclick="preset('after','快递三天了还没到，帮我催一下',document.getElementById('b6'))">物流催件</button></div>
<input id="after" value="75B 有点勒，想换个大一码的">
<button id="b6" onclick="run('api/after',{message:val('after')},'o6')">分诊</button><div class="out" id="o6"></div></div>
<h2 class="sec" id="method">设计原则</h2>
<p class="lede">自动化交付的标准，不是演示效果。</p>
<div class="principles">
<div class="pri"><b>先验证价值，再增加自动化</b><p>每个模块有明确验收方式，不为了 AI 而 AI。</p></div>
<div class="pri"><b>写操作人工确认</b><p>价格、退款、客户承诺类动作只生成建议，发送前人工闸门。</p></div>
<div class="pri"><b>禁止编造</b><p>知识问答带引用来源，检索不到明说并转人工。</p></div>
<div class="pri"><b>失败要降级</b><p>上游封号、限流、余额耗尽时自动切换，业务无感知。</p></div>
<div class="pri"><b>接入解耦</b><p>核心能力与客户系统隔适配层，换系统不动核心。</p></div>
<div class="pri"><b>数据诚实</b><p>演示数据标注构造示例，自动化不冒充人工核实。</p></div>
</div>
</div>
<footer>Hush AI Delivery Kit · MIT 开源 · 本地运行：git clone 后 python app.py</footer>
<script>
var MODS=[
 ["rag-qa","知识库问答","客服/销售","客服反复回答同类问题，答法不统一，AI 回答怕编造。","带引用回答，答不上来转人工；未答问题周报回灌，知识库越用越准。"],
 ["size-recommend","尺码推荐","电商客服","尺码咨询占内衣客服量三成，尺码不合是退货第一大原因。","版型+退货分布算最优尺码并给理由，数据不足转人工不猜。"],
 ["lead-assistant","销售线索助手","汽车/大宗销售","线索跟进靠个人经验，高意向客户被埋没。","会话提取预算/车型/置换，意向分级带依据，报价只生成建议。"],
 ["content-gen","内容生成","电商运营","上新节奏快，标题/详情/脚本产能跟不上，功效宣称易违规。","参数为唯一事实源生成三类内容，违禁词规则校验拦截。"],
 ["review-alert","评论预警","电商售后","差评靠人工巡店发现，响应慢伤转化与体验分。","自动分类+严重度分级+回复草稿，紧急差评 1 小时响应。"],
 ["after-sales","售后工单分诊","电商售后","售后消息混在一起，紧急投诉和普通催件同等排队，退款承诺靠客服临场发挥。","意图分诊+升级风险检测+处理路径与信息清单，退款与投诉永远过人工闸门。"],
 ["feishu-bot","飞书智能客服","企业协作","员工反复问制度流程，HR/行政被重复问题淹没；AI 接不进协作系统。","长连接真接入飞书，知识库带引用回复，答不上转人工，未答沉淀清单。已在运行。"],
 ["gateway-fallback","网关容灾","AI 基础设施","上游封号、限流、余额耗尽时业务直接报错。","真实对话探活+健康评分+自动降级，源自生产网关运维经验。"]];
document.getElementById('gallery').innerHTML=MODS.map(function(m){
 return '<div class="mod"><span class="tag">'+m[2]+'</span><h3>'+m[1]+'</h3><p class="en">'+m[0]+'</p>'
 +'<p class="pain"><b>问题：</b>'+m[3]+'</p><p class="val"><b>价值：</b>'+m[4]+'</p>'
 +'<div class="acts"><a href="#'+({'rag-qa':'try-chat','size-recommend':'try-chat','lead-assistant':'try-lead','content-gen':'try-content','review-alert':'try-review','after-sales':'try-after','gateway-fallback':'try','feishu-bot':'try-chat'}[m[0]])+'">在线试</a>'
 +'<a href="https://github.com/H3108/hush-ai-delivery-kit/tree/main/'+(m[0]==='feishu-bot'?'adapters/feishu':'modules/'+m[0])+'+'">看代码</a>'
 +'<a href="https://github.com/H3108/hush-ai-delivery-kit/archive/refs/heads/main.zip">下载</a>'
 +'<a href="https://github.com/H3108/hush-ai-delivery-kit/tree/main/skills/'+m[0]+'">装 Skill</a></div></div>'}).join('');
function addMsg(text,cls,src){
 const d=document.createElement('div');d.className='msg '+cls;d.textContent=text;
 if(src){const sp=document.createElement('span');sp.className='src';sp.textContent=src;d.appendChild(sp)}
 const b=document.getElementById('chatBody');b.appendChild(d);b.scrollTop=b.scrollHeight;return d;
}
async function askChat(q){
 addMsg(q,'me');
 const m=q.match(/(\d{2}[A-D])/);
 const typing=addMsg('正在输入…','bot');
 let reply,src='';
 if(m){
   const r=await (await fetch('api/size',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({usual_size:m[1]})})).json();
   reply=r.ok?('推荐您选 '+r.size+'。'+r.reason):r.reason;
   src='尺码推荐引擎 · 基于版型与退货分布';
 }else{
   const r=await (await fetch('api/rag',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q})})).json();
   reply=r.reply;
   src=r.sources&&r.sources.length?('引用来源：'+r.sources.join('、')):'已转人工客服';
 }
 typing.textContent=reply;
 if(src){const sp=document.createElement('span');sp.className='src';sp.textContent=src;typing.appendChild(sp)}
}
function sendChat(){const i=document.getElementById('chatIn');if(i.value.trim()){askChat(i.value.trim());i.value=''}}
function val(id){return document.getElementById(id).value}
function fmt(path,d){
 if(path==='api/size') return d.ok?('推荐尺码 '+d.size+'（退货率约 '+Math.round(d.return_rate*100)+'%）\\n'+d.reason):d.reason;
 if(path==='api/rag') return d.reply+(d.sources&&d.sources.length?('\\n\\n引用来源：'+d.sources.join('、')):'');
 if(path==='api/lead') return d.level+'（'+d.score+' 分）\\n依据：'+d.basis.join('；')+'\\n跟进：'+d.follow_up;
 if(path==='api/content') return '标题：'+d.title+'\\n\\n详情：'+d.detail+'\\n\\n脚本：\\n'+d.script+(Object.keys(d.warnings||{}).length?('\\n\\n⚠ 校验警告：'+JSON.stringify(d.warnings)):'\\n\\n✓ 违禁词校验通过');
 if(path==='api/after') return d.intent+' · '+d.priority+(d.human_gate?' · 人工闸门':'')+'\\n路径：'+d.route+(d.need.length?('\\n需集齐：'+d.need.join('、')):'')+(d.reply_draft?('\\n回复草稿：'+d.reply_draft):'');
 if(path==='api/review') return d.categories.join('/')+' · '+d.level+'（'+d.sla+'）\\n回复草稿：'+d.reply_draft;
 return JSON.stringify(d,null,2);
}
async function run(path,data,out){
 const el=document.getElementById(out);el.style.display='block';el.textContent='处理中…';
 const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
 el.textContent=fmt(path,await r.json());
}
function preset(id,text,btn){document.getElementById(id).value=text;btn.click()}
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
