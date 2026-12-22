---
name: lead-assistant
description: 销售线索意向分级与跟进建议。拿到客户会话记录需要判断意向时使用。
---

# 线索助手

```bash
python3 -c "
import sys; sys.path.insert(0,'modules/lead-assistant')
from lead_assistant import analyze
print(analyze('客户会话原文…'))
"
```

报价与承诺类动作只生成建议，发送前必须人工确认。
