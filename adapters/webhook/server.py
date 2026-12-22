"""Webhook 接入示例：企微/飞书/抖音客服消息 → rag-qa → 回复。

企业系统只要能发 HTTP 请求就能接：把客户消息 POST 到 /webhook，
返回带引用的回复；答不上来返回 transfer_to_human 标记，由客服系统转人工。

    python adapters/webhook/server.py        # 监听 127.0.0.1:8766
    curl -X POST localhost:8766/webhook -d '{"question":"尺码不合能换吗？"}'
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "modules", "rag-qa"))
from rag_qa import KnowledgeBase, answer

KB = KnowledgeBase()
KB.add("退换货政策：尺码不合可免费换码一次，运费店铺承担。", "店铺售后政策")
KB.add("发货规则：现货款 48 小时内发货，未发货可修改地址。", "店铺发货规则")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        result = answer(KB, data.get("question", ""))
        body = json.dumps(result, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("webhook 已启动：POST http://127.0.0.1:8766/webhook")
    HTTPServer(("127.0.0.1", 8766), Handler).serve_forever()
