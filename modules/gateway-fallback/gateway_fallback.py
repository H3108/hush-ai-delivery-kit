"""模型网关容灾：多渠道探活 → 健康评分 → 自动切换。

生产经验：只查模型列表会假阳性（账号被封时列表仍返回 200），
必须用真实对话探活。渠道按健康分排序，失败自动降级到下一渠道。
"""
import json
import time
import urllib.request


class Channel:
    def __init__(self, name, base, key, model):
        self.name, self.base, self.key, self.model = name, base, key, model
        self.score = 100.0
        self.last_error = ""

    def probe(self, timeout=15) -> bool:
        """真实对话探活：发一条最小消息，拿到回复才算活。"""
        try:
            req = urllib.request.Request(
                f"{self.base.rstrip('/')}/chat/completions",
                data=json.dumps({"model": self.model, "max_tokens": 8,
                                 "messages": [{"role": "user", "content": "ping"}]}).encode(),
                headers={"Authorization": f"Bearer {self.key}",
                         "Content-Type": "application/json"})
            t0 = time.time()
            with urllib.request.urlopen(req, timeout=timeout) as r:
                ok = bool(json.load(r)["choices"][0]["message"]["content"])
            latency = time.time() - t0
            self.score = min(100, self.score + 5) - min(20, latency * 2)
            return ok
        except Exception as e:  # 封号/限流/余额不足都走这里
            self.last_error = f"{type(e).__name__}: {e}"[:120]
            self.score = max(0, self.score - 40)
            return False


class Gateway:
    def __init__(self, channels: list[Channel]):
        self.channels = channels

    def healthy_order(self) -> list[Channel]:
        return sorted(self.channels, key=lambda c: -c.score)

    def chat(self, messages, timeout=60) -> dict:
        errors = []
        for ch in self.healthy_order():
            try:
                req = urllib.request.Request(
                    f"{ch.base.rstrip('/')}/chat/completions",
                    data=json.dumps({"model": ch.model, "messages": messages}).encode(),
                    headers={"Authorization": f"Bearer {ch.key}",
                             "Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    data = json.load(r)
                return {"channel": ch.name,
                        "reply": data["choices"][0]["message"]["content"]}
            except Exception as e:
                ch.score = max(0, ch.score - 40)
                ch.last_error = f"{type(e).__name__}: {e}"[:120]
                errors.append(f"{ch.name}: {ch.last_error}")
        return {"channel": None, "reply": "", "errors": errors}
