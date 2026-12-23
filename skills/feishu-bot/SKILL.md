---
name: feishu-bot
description: 飞书 IM 智能客服：长连接收消息，知识库带引用回复，答不上转人工
---

# 飞书 IM 智能客服

把 rag-qa 接进飞书企业协作：内部问答、B2B 支持群、业务入口。

## 用法
见 adapters/feishu/README.md：建应用→配环境变量→灌知识库→启动 bot.py。

## 边界
高风险意图转人工，低置信度不编造，未答问题沉淀清单。
