"""企业知识库问答：切分 → 检索 → 带引用回答 → 低置信度转人工。

零重框架实现：本地 TF-IDF 检索开箱可跑；配置 AI_API_BASE/AI_API_KEY/AI_MODEL
后用 LLM 生成回答（OpenAI 兼容接口），未配置时降级为抽取式回答。
设计要点：回答必须带引用来源；检索不到就明说并转人工，禁止编造。
"""
import math
import os
import re
from collections import Counter


def chunk(text: str, source: str, size: int = 220) -> list[dict]:
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, buf = [], ""
    for p in paras:
        if len(buf) + len(p) > size and buf:
            chunks.append({"text": buf, "source": source})
            buf = p
        else:
            buf = f"{buf}\n{p}" if buf else p
    if buf:
        chunks.append({"text": buf, "source": source})
    return chunks


def _tokens(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]", s.lower())


class KnowledgeBase:
    def __init__(self):
        self.chunks: list[dict] = []
        self._idf: dict[str, float] = {}

    def add(self, text: str, source: str):
        self.chunks.extend(chunk(text, source))
        df = Counter()
        for c in self.chunks:
            df.update(set(_tokens(c["text"])))
        n = len(self.chunks)
        self._idf = {t: math.log((n + 1) / (d + 1)) + 1 for t, d in df.items()}

    def search(self, query: str, top_k: int = 3) -> list[tuple[float, dict]]:
        q = Counter(_tokens(query))
        scored = []
        for c in self.chunks:
            tf = Counter(_tokens(c["text"]))
            score = sum(q[t] * tf.get(t, 0) * self._idf.get(t, 1) for t in q)
            norm = math.sqrt(sum(v * v for v in tf.values())) or 1
            scored.append((score / norm, c))
        scored.sort(key=lambda x: -x[0])
        return [(s, c) for s, c in scored[:top_k] if s > 0]


def answer(kb: KnowledgeBase, query: str, threshold: float = 0.6) -> dict:
    hits = kb.search(query)
    if not hits or hits[0][0] < threshold:
        return {"ok": False, "action": "transfer_to_human",
                "reply": "这个问题我暂时没有查到准确信息，为您转接人工客服确认。",
                "sources": []}
    context = "\n".join(f"[{c['source']}] {c['text']}" for _, c in hits)
    sources = sorted({c["source"] for _, c in hits})
    base, key, model = (os.getenv("AI_API_BASE"), os.getenv("AI_API_KEY"),
                        os.getenv("AI_MODEL", "gpt-4o-mini"))
    if base and key:
        import json, urllib.request
        req = urllib.request.Request(
            f"{base.rstrip('/')}/chat/completions",
            data=json.dumps({"model": model, "messages": [
                {"role": "system", "content": "只根据给定资料回答，资料没有的就说不知道，不要编造。"},
                {"role": "user", "content": f"资料：\n{context}\n\n问题：{query}"}]}).encode(),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            reply = json.load(r)["choices"][0]["message"]["content"]
    else:
        reply = hits[0][1]["text"]
    return {"ok": True, "reply": reply, "sources": sources,
            "confidence": round(hits[0][0], 2)}
