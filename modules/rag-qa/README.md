# rag-qa · 企业知识库问答

**问题**：客服/销售反复回答同类问题，答法不统一，AI 回答怕编造。
**方案**：文档切分 → 检索 → 带引用回答；检索不到明说并转人工，禁止编造。
**对应场景**：[汽车方案·车型资料知识库](https://hush7.online/case/auto-ai-delivery) / [电商方案·智能客服](https://hush7.online/case/ecommerce-ai)

```bash
python demo.py   # 本地 TF-IDF 检索，零配置
# 接 LLM 生成：AI_API_BASE=... AI_API_KEY=... AI_MODEL=... python demo.py
```
