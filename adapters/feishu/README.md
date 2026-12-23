# 飞书 IM 智能客服适配器

把 Kit 的 rag-qa 能力接进飞书：员工/客户在飞书里发消息，机器人带引用回复，答不上转人工，未答问题沉淀清单。

## 原理
飞书长连接收消息（无需公网回调）→ 售后高风险意图转人工 → 知识库检索 → LLM 带引用回答 → 低置信度转人工并记录未答。

## 快速开始
1. 飞书开放平台建自建应用，启用机器人，开通 `im:message`、`im:message:send_as_bot`，事件订阅选长连接并订阅 `im.message.receive_v1`，发布版本。
2. 配置环境变量：`FEISHU_APP_ID`、`FEISHU_APP_SECRET`、`AI_API_BASE`、`AI_API_KEY`、`AI_MODEL`（OpenAI 兼容接口）。
3. 灌知识库：`python3 ingest.py docs/*.md`
4. 启动：`pip install lark-oapi && python3 bot.py`

## 边界
退款、投诉等高风险意图直接转人工；检索不到不编造；承诺类话术人工确认。
