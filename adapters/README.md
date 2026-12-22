# 接入适配层

核心能力与客户系统解耦，接入成本在适配层，不动核心模块。四种接入方式按客户条件选：

| 方式 | 适合谁 | 状态 |
|---|---|---|
| [Webhook](webhook/) | 企微/飞书/抖音客服、自有系统，能发 HTTP 就能接 | ✅ 可运行示例 |
| [n8n 模板](n8n/) | 企业已有 n8n，导入工作流即用 | ✅ 可导入 JSON |
| REST API | 客户系统有 API（订单/库存/CRM） | 规划 |
| CSV/Excel | 无 API 的店铺，导入导出兜底 | 规划 |

## Webhook 快速验证

```bash
python adapters/webhook/server.py
curl -X POST localhost:8766/webhook -d '{"question":"尺码不合能换吗？"}'
# {"ok": true, "reply": "…", "sources": ["店铺售后政策"]}
```
