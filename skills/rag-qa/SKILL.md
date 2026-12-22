---
name: rag-qa
description: 企业知识库问答。回答商品、售后、发货等需查资料的问题时使用，禁止凭记忆编造。
---

# 知识库问答

```bash
python3 -c "
import sys; sys.path.insert(0,'modules/rag-qa')
from rag_qa import KnowledgeBase, answer
kb = KnowledgeBase(); kb.add('退换货政策文本…', source='售后政策')
print(answer(kb, '尺码不合能换吗？'))
"
```

回答必须带来源；ok=false 时转人工。配置 AI_API_BASE/AI_API_KEY/AI_MODEL 后用 LLM 生成。
