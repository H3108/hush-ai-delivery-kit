"""演示：用不可达渠道模拟封号/故障，验证自动降级顺序（无需真实 key）。"""
from gateway_fallback import Channel, Gateway
chs = [Channel("主力渠道(已封)", "http://127.0.0.1:9/v1", "x", "m"),
       Channel("备用渠道", "http://127.0.0.1:9/v1", "x", "m")]
gw = Gateway(chs)
for ch in chs:
    print(ch.name, "探活:", ch.probe(timeout=2), "健康分:", ch.score, ch.last_error[:60])
print("降级顺序:", [c.name for c in gw.healthy_order()])
print(gw.chat([{"role": "user", "content": "hi"}], timeout=2))
