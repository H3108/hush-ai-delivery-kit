---
name: size-recommend
description: 内衣尺码杯型推荐。客户问尺码怎么选、平时穿某码选哪码时使用。
---

# 尺码推荐

运行（在仓库根目录）：

```bash
python3 -c "
import sys; sys.path.insert(0,'modules/size-recommend')
from size_recommend import Product, recommend
p = Product('凉感冰丝无钢圈款', -0.5, {'75B':.16,'75C':.08}, '三排扣可调节')
print(recommend(p, '75B'))
"
```

把平时尺码换成客户的尺码，商品数据换成店铺真实版型偏移与退货分布。
返回 ok=false 时转人工，不要自行猜测尺码。
