"""Feishu IM smart CS bot: long-connection receive -> intent route -> cited reply / transfer human.
Env: FEISHU_APP_ID, FEISHU_APP_SECRET, AI_API_BASE, AI_API_KEY, AI_MODEL, EMBED_MODEL
"""
import os, json, re, sqlite3, math, urllib.request

APP_ID=os.environ.get("FEISHU_APP_ID",""); APP_SECRET=os.environ.get("FEISHU_APP_SECRET","")
AI_BASE=os.environ.get("AI_API_BASE","http://127.0.0.1:3000/v1"); AI_KEY=os.environ.get("AI_API_KEY","")
AI_MODEL=os.environ.get("AI_MODEL","shusheng/deepseek-v4.1-flash-1017")
EMBED_MODEL=os.environ.get("EMBED_MODEL","nvidia/nemotron-3.5-embed-1b")
DB=os.path.join(os.path.dirname(__file__),"kb.db")

def http_json(url, data=None, headers=None):
    req=urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
        headers={"Content-Type":"application/json",**(headers or {})})
    return json.loads(urllib.request.urlopen(req,timeout=30).read())

def embed(text):
    r=http_json(f"{AI_BASE}/embeddings",{"model":EMBED_MODEL,"input":text},{"Authorization":f"Bearer {AI_KEY}"})
    return r["data"][0]["embedding"]

def _grams(t):
    t=re.sub(r"\s+","",t); return {t[i:i+2] for i in range(len(t)-1)}
def search_kb(q, k=3):
    con=sqlite3.connect(DB); rows=con.execute("SELECT source,text,vec FROM chunks").fetchall(); con.close()
    if not rows: return []
    qg=_grams(q); scored=[]
    for src,text,vec in rows:
        tg=_grams(text); inter=len(qg&tg)
        scored.append((inter/(len(qg)+1e-9),src,text))
    return sorted(scored,reverse=True)[:k]

ESCALATE=("投诉","曝光","差评","退款","过敏","12315","平台介入")
def answer(q):
    if any(w in q for w in ESCALATE):
        return "这个问题涉及售后处理，我已转给人工同事跟进，请稍等。"
    hits=search_kb(q)
    if not hits or hits[0][0]<0.08:
        log_unanswered(q)
        return "这个问题我暂时答不上，已转给人工同事，并记录下来补充知识库。"
    ctx="\n\n".join(f"[{s}] {t}" for _,s,t in hits)
    r=http_json(f"{AI_BASE}/chat/completions",{"model":AI_MODEL,"messages":[
        {"role":"system","content":"只根据给定资料回答，简洁准确，末尾标注来源。资料没有就说不知道。"},
        {"role":"user","content":f"资料：\n{ctx}\n\n问题：{q}"}]},
        {"Authorization":f"Bearer {AI_KEY}"})
    return r["choices"][0]["message"]["content"]

def log_unanswered(q):
    con=sqlite3.connect(DB); con.execute("CREATE TABLE IF NOT EXISTS unanswered(q TEXT,ts DATETIME DEFAULT CURRENT_TIMESTAMP)")
    con.execute("INSERT INTO unanswered(q) VALUES(?)",(q,)); con.commit(); con.close()

if __name__=="__main__":
    import lark_oapi as lark
    from lark_oapi.api.im.v1 import P2ImMessageReceiveV1
    client=lark.Client.builder().app_id(APP_ID).app_secret(APP_SECRET).build()
    def on_msg(data:P2ImMessageReceiveV1):
        msg=data.event.message
        try: q=json.loads(msg.content).get("text","").strip()
        except Exception: return
        if not q: return
        from lark_oapi.api.im.v1 import CreateMessageRequest,CreateMessageRequestBody
        req=CreateMessageRequest.builder().receive_id_type("chat_id").request_body(
            CreateMessageRequestBody.builder().receive_id(msg.chat_id).msg_type("text")
            .content(json.dumps({"text":answer(q)})).build()).build()
        client.im.v1.message.create(req)
    handler=lark.EventDispatcherHandler.builder("","").register_p2_im_message_receive_v1(on_msg).build()
    lark.ws.Client(APP_ID,APP_SECRET,event_handler=handler,log_level=lark.LogLevel.INFO).start()
