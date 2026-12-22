# Hush AI Delivery Kit

企业 AI 落地可运行模块集。不是又一个 Agent 框架，而是把行业方案里可执行的部分抽成独立模块：每个模块解决一个真实业务问题，带演示数据，克隆下来就能跑。

配套行业方案：[汽车集团 AI 落地实施方案](https://hush7.online/case/auto-ai-delivery) · [女性内衣电商 AI 运营方案](https://hush7.online/case/ecommerce-ai) · [流程自动化案例](https://hush7.online/case/automation)

## 三层结构

| 层 | 内容 | 说明 |
|---|---|---|
| 核心模块 `modules/` | rag-qa / size-recommend / lead-assistant | 纯 Python 能力实现，不依赖任何平台 |
| 场景配方 `recipes/` | 小自动化流 | 用核心模块拼出的企业小场景，持续扩充 |
| 接入适配 `adapters/` | REST / CSV / Webhook / n8n 模板 | 核心能力与客户系统解耦，接入成本在适配层 |

每个模块同时打包为 Agent Skill（`skills/`），Hermes / Claude 等 Agent 可直接调用。n8n 为可选接入方式：企业已有 n8n 可导入模板，没有就直接跑脚本。

## 模块一览

| 模块 | 解决的问题 | 对应方案场景 | 运行 |
|---|---|---|---|
| [rag-qa](modules/rag-qa/) | 企业知识问答：带引用、答不上来转人工 | 汽车知识库 / 电商智能客服 | `python modules/rag-qa/demo.py` |
| [size-recommend](modules/size-recommend/) | 尺码杯型推荐：版型+退货分布驱动 | 电商智能客服 | `python modules/size-recommend/demo.py` |
| [lead-assistant](modules/lead-assistant/) | 销售线索提取、意向识别、跟进话术 | 汽车销售线索跟进 | `python modules/lead-assistant/demo.py` |
| [content-gen](modules/content-gen/) | 商品标题/详情/短视频脚本 + 违禁词校验 | 电商内容生产 | `python modules/content-gen/demo.py` |
| [review-alert](modules/review-alert/) | 评论分类、差评预警、回复草稿 | 电商评论与售后 | `python modules/review-alert/demo.py` |
| [gateway-fallback](modules/gateway-fallback/) | 多渠道探活、健康评分、自动切换 | 网关自动化运维 | `python modules/gateway-fallback/demo.py` |

## 设计原则

- **先验证价值，再增加自动化**：每个模块有明确的验收方式，不为了 AI 而 AI
- **写操作人工确认**：涉及价格、退款、客户承诺的动作一律留人工闸门
- **数据诚实**：演示数据为构造示例，结构真实、可替换为自有数据；回答带引用来源
- **零重框架**：标准库优先，LLM/Embedding 走 OpenAI 兼容接口，可接任意网关或云厂商

## 在线试用

👉 [hush7.online/kit](https://hush7.online/kit/) —— 不装任何东西，浏览器里直接试五个模块。

## 快速开始

```bash
git clone https://github.com/H3108/hush-ai-delivery-kit.git
cd hush-ai-delivery-kit
python app.py   # 网页版：打开 http://127.0.0.1:8765 直接试用全部模块
python modules/size-recommend/demo.py   # 或单独跑某个模块演示
```

需要 LLM 的模块通过环境变量配置：`AI_API_BASE`、`AI_API_KEY`、`AI_MODEL`（OpenAI 兼容接口）。未配置时自动降级为本地规则演示。

## License

MIT
