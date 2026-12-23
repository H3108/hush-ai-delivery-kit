# Hush AI Delivery Kit

[![CI](https://github.com/H3108/hush-ai-delivery-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/H3108/hush-ai-delivery-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)

**企业 AI 落地可运行模块集。** 不是又一个 Agent 框架，而是把行业方案里可执行的部分抽成独立模块：每个模块解决一个真实业务问题，带演示数据、带测试，克隆下来就能跑。

👉 **[在线试用](https://hush7.online/kit/)** —— 不装任何东西，浏览器里直接试五个模块。

配套行业方案：[汽车集团 AI 落地实施方案](https://hush7.online/case/auto-ai-delivery) · [女性内衣电商 AI 运营方案](https://hush7.online/case/ecommerce-ai) · [流程自动化案例](https://hush7.online/case/automation)

## 模块一览

| 模块 | 解决的问题 | 对应方案场景 | 试用 |
|---|---|---|---|
| [rag-qa](modules/rag-qa/) | 企业知识问答：带引用、答不上来转人工 | 汽车知识库 / 电商智能客服 | [在线](https://hush7.online/kit/) |
| [size-recommend](modules/size-recommend/) | 尺码杯型推荐：版型+退货分布驱动 | 电商智能客服 | [在线](https://hush7.online/kit/) |
| [lead-assistant](modules/lead-assistant/) | 销售线索提取、意向识别、跟进话术 | 汽车销售线索跟进 | [在线](https://hush7.online/kit/) |
| [content-gen](modules/content-gen/) | 商品标题/详情/短视频脚本 + 违禁词校验 | 电商内容生产 | [在线](https://hush7.online/kit/) |
| [review-alert](modules/review-alert/) | 评论分类、差评预警、回复草稿 | 电商评论与售后 | [在线](https://hush7.online/kit/) |
| [gateway-fallback](modules/gateway-fallback/) | 多渠道探活、健康评分、自动切换 | 网关自动化运维 | `python modules/gateway-fallback/demo.py` |
| [after-sales](modules/after-sales/) | 售后工单分诊：意图、升级风险、处理路径、回复草稿 | 电商评论与售后 | `python kit.py after "想换码"` |

## 三种用法

**1. 网页版（零依赖）**

```bash
git clone https://github.com/H3108/hush-ai-delivery-kit.git
cd hush-ai-delivery-kit
python kit.py        # 网页版：打开 http://127.0.0.1:8765
python kit.py size 75B   # 或命令行直接用单个模块
```

**2. Agent Skill** —— `skills/` 下每个模块一份 SKILL.md，Hermes / Claude 等 Agent 加载后按说明直接调用，转人工与人工确认闸门写明在技能里。

**3. 代码集成** —— 每个模块是独立 Python 包，接口清晰；`adapters/` 是接入层：REST / CSV / Webhook / 飞书 IM，n8n 模板可选。核心能力与客户系统解耦，接入成本在适配层，不动核心。

## 三层结构

| 层 | 内容 | 说明 |
|---|---|---|
| 核心模块 `modules/` | 能力模块，持续扩充 | 纯 Python，不依赖任何平台 |
| 场景配方 `recipes/` | 小自动化流 | 用核心模块拼出的企业小场景，持续扩充 |
| 接入适配 `adapters/` | Webhook / n8n / 飞书 IM | 接进客户系统的那一层 |

## 设计原则

- **先验证价值，再增加自动化**：每个模块有明确验收方式，不为了 AI 而 AI
- **写操作人工确认**：价格、退款、客户承诺类动作一律留人工闸门
- **禁止编造**：知识问答带引用来源，检索不到明说并转人工
- **数据诚实**：演示数据为构造示例，结构真实、可替换为自有数据
- **零重框架**：标准库优先，LLM/Embedding 走 OpenAI 兼容接口，可接任意网关或云厂商

## 测试

```bash
python tests/test_modules.py   # 核心行为测试
```

CI 在每次推送时自动跑测试与全部模块演示。

## License

MIT
