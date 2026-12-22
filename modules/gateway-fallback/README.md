# gateway-fallback · 模型网关容灾

**问题**：上游封号、限流、余额耗尽时业务直接报错；只查模型列表会假阳性。
**方案**：真实对话探活 + 健康评分 + 失败自动降级到下一渠道。源自生产环境网关运维经验的开源简化版。
**对应场景**：[流程自动化案例·LLM 网关运维](https://hush7.online/case/automation)

```bash
python demo.py
```
