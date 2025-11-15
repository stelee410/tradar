# AI情绪分析交易策略 (AI Sentiment Strategy)

## 📖 概述

AI情绪分析策略是基于大语言模型（GPT-4o）的先进交易策略，它通过分析市场技术指标和价格走势来判断市场情绪，并结合传统技术分析进行交易决策。

## 🎯 策略原理

### 核心理念

传统技术分析策略依赖固定的规则和阈值，而AI情绪策略能够：
- 🧠 **智能分析** - 综合考虑多个技术指标的相互关系
- 📊 **情境理解** - 根据市场环境动态调整判断标准
- 🔍 **模式识别** - 识别复杂的市场模式和信号
- ⚖️ **风险评估** - 提供置信度评分，量化交易信号强度

### 工作流程

```
获取市场数据
    ↓
计算技术指标
(RSI, SMA, MACD, Volume)
    ↓
构建市场上下文
    ↓
AI分析市场情绪 → 生成交易信号 + 置信度
    ↓
技术指标确认
    ↓
执行交易
```

## ✨ 核心特性

### 1. AI驱动的市场分析

每隔一定周期（默认6个bar = 1天），AI会分析：

**价格动态**:
- 当前价格
- 1日/1周涨跌幅
- 周期内高点/低点

**技术指标**:
- RSI (相对强弱指标)
- 快速/慢速移动平均线
- MACD及其信号线
- MACD柱状图

**成交量**:
- 当前成交量
- 平均成交量
- 成交量比率

**趋势信息**:
- 整体趋势方向
- 价格与均线的偏离程度

### 2. 智能信号生成

AI会返回三个关键信息：

| 字段 | 类型 | 说明 |
|------|------|------|
| `signal` | buy/sell/hold | 交易信号 |
| `confidence` | 0.0-1.0 | 置信度分数 |
| `reasoning` | string | 决策理由 |

**示例输出**:
```json
{
    "signal": "buy",
    "confidence": 0.85,
    "reasoning": "RSI显示超卖，MACD即将金叉，成交量放大确认，建议买入"
}
```

### 3. 多层验证机制

**买入条件** (必须同时满足):
1. ✅ AI建议买入 (signal = 'buy')
2. ✅ 高置信度 (confidence >= 0.7)
3. ✅ 技术确认:
   - RSI < 70 (未超买)
   - 快速均线 > 慢速均线 (上升趋势)
   - 成交量 > 平均成交量 × 0.8

**卖出条件** (满足任一):
1. AI建议卖出且高置信度
2. RSI > 80 (严重超买)
3. 快速均线 < 慢速均线 (趋势反转)
4. 价格 < 买入价 × 0.95 (5%止损)

## 🔧 策略参数

| 参数名 | 默认值 | 范围 | 说明 |
|--------|--------|------|------|
| `rsi_period` | 84 | 30-300 | RSI周期（4小时） |
| `sma_fast` | 60 | 30-180 | 快速均线周期 |
| `sma_slow` | 180 | 90-600 | 慢速均线周期 |
| `volume_period` | 120 | 60-300 | 成交量均线周期 |
| `analysis_frequency` | 6 | 1-24 | AI分析频率（每N个bar） |
| `confidence_threshold` | 0.7 | 0.5-0.95 | 置信度阈值 |
| `use_ai` | True | True/False | 是否启用AI分析 |

## 📝 使用方法

### 方法1: GUI界面

```bash
# 1. 设置API密钥
set OPENAI_API_KEY=your-api-key-here

# 2. 启动GUI
python gui.py

# 3. 在界面中：
#    - 选择 "AI Sentiment Strategy"
#    - 设置股票代码和日期
#    - 调整参数（可选）
#    - 点击 "Run Backtest"
```

**GUI中的参数调整**:
- ✅ 所有技术指标参数可调
- ✅ AI分析频率可调
- ✅ 置信度阈值可调
- ✅ 可开启/关闭AI分析

### 方法2: 命令行

```bash
# 设置API密钥
set OPENAI_API_KEY=your-api-key-here

# 运行策略
python main.py --strategy ai_sentiment --symbol AAPL --start-date 2024-10-01 --end-date 2024-12-31
```

### 方法3: 测试脚本

```bash
python test_ai_sentiment.py
```

### 方法4: 代码调用

```python
from strategies.ai_sentiment import AISentimentStrategy
from backtest import run_backtest

# 自定义参数
strategy_params = {
    'rsi_period': 84,
    'sma_fast': 60,
    'sma_slow': 180,
    'analysis_frequency': 6,
    'confidence_threshold': 0.75,
    'use_ai': True
}

# 运行回测
engine, results = run_backtest(
    strategy_class=AISentimentStrategy,
    symbol='AAPL',
    start_date='2024-01-01',
    end_date='2024-12-31',
    initial_cash=10000.0,
    commission=0.001,
    plot=True,
    strategy_params=strategy_params
)
```

## 🔑 API密钥设置

### Windows
```cmd
# 临时设置（当前会话）
set OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx

# 永久设置
setx OPENAI_API_KEY "sk-proj-xxxxxxxxxxxxx"
```

### Linux/Mac
```bash
# 临时设置
export OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx

# 永久设置（添加到 ~/.bashrc 或 ~/.zshrc）
echo 'export OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx' >> ~/.bashrc
source ~/.bashrc
```

## ⚙️ AI分析示例

### 输入给AI的市场数据

```
市场数据（4小时K线）:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
价格信息:
- 当前价格: $182.45
- 1日涨跌: +2.34%
- 1周涨跌: -1.82%
- 周期内高点: $195.20
- 周期内低点: $167.80

技术指标:
- RSI (84周期): 58.23
- 快速均线 (60周期): $180.12
- 慢速均线 (180周期): $177.89
- MACD: 0.8234
- MACD信号线: 0.6543
- MACD柱状图: 0.1691

成交量分析:
- 当前成交量: 45820000
- 平均成交量: 38650000
- 成交量比率: 1.19x

趋势分析:
- 整体趋势: upward
- 价格 vs 快速均线: +1.29%
- 价格 vs 慢速均线: +2.56%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### AI的分析输出

```json
{
    "signal": "buy",
    "confidence": 0.82,
    "reasoning": "价格突破快速均线且MACD金叉形成，成交量放大确认上涨动能。RSI处于中性区域，未出现超买。短期上涨趋势明确，建议买入。"
}
```

## 💡 策略优势

### vs 传统技术分析策略

| 特性 | 传统策略 | AI情绪策略 |
|------|----------|------------|
| **信号生成** | 固定规则 | 动态AI分析 |
| **市场适应** | 静态阈值 | 情境感知 |
| **多指标综合** | 简单逻辑 | 智能权衡 |
| **风险评估** | 二元判断 | 置信度评分 |
| **可解释性** | 规则明确 | AI提供理由 |

### 适用场景

✅ **推荐使用**:
- 市场环境复杂多变
- 需要综合多个技术指标
- 希望获得交易理由和置信度
- 有OpenAI API访问权限

❌ **不推荐使用**:
- 追求极快的执行速度
- 没有API密钥
- 偏好完全基于规则的系统
- 成本敏感（API调用费用）

## 💰 成本考虑

### API调用频率

默认配置下（`analysis_frequency=6`）:
- 每天分析1次（4小时线，每6个bar）
- 90天回测 ≈ 90次AI调用
- 估计成本: **$0.90 - $4.50**

### 优化建议

降低成本的方法：
1. **增加分析频率参数** - 如设为12（每2天分析1次）
2. **缩短回测周期** - 如只测试30天
3. **关闭AI分析** - 设置`use_ai=False`，仅用技术指标

## 🎯 参数调优建议

### 保守型配置

```python
{
    'analysis_frequency': 12,      # 每2天分析一次
    'confidence_threshold': 0.80,  # 高置信度要求
    'rsi_period': 120,             # 更长周期RSI
    'sma_slow': 240,               # 更长周期慢均线
}
```

### 激进型配置

```python
{
    'analysis_frequency': 6,       # 每天分析
    'confidence_threshold': 0.65,  # 较低置信度要求
    'rsi_period': 60,              # 更短周期RSI
    'sma_fast': 48,                # 更短周期快均线
}
```

### 平衡型配置（默认）

```python
{
    'analysis_frequency': 6,
    'confidence_threshold': 0.70,
    'rsi_period': 84,
    'sma_fast': 60,
    'sma_slow': 180,
}
```

## 📊 性能特点

### 优势

1. **智能决策** - AI综合分析多个指标，避免单一指标误判
2. **置信度评分** - 量化信号强度，可设置风险阈值
3. **可解释性** - AI提供决策理由，便于理解和优化
4. **适应性强** - 可处理不同市场环境和波动模式

### 局限

1. **API依赖** - 需要稳定的网络和OpenAI API访问
2. **调用成本** - 频繁分析会产生API费用
3. **响应延迟** - AI分析需要1-3秒，不适合高频交易
4. **历史数据** - 仅基于技术指标，不包含新闻/社交媒体

## 🔍 故障排查

### 问题1: "OPENAI_API_KEY not set"

**原因**: 未设置环境变量

**解决方案**:
```bash
# Windows
set OPENAI_API_KEY=your-key-here

# 或在代码中设置
import os
os.environ['OPENAI_API_KEY'] = 'your-key-here'
```

### 问题2: API调用失败

**可能原因**:
- 网络连接问题
- API密钥无效
- API配额用尽
- 请求超时

**解决方案**:
1. 检查网络连接
2. 验证API密钥有效性
3. 检查OpenAI账户余额
4. 增加重试机制

### 问题3: AI分析结果不理想

**原因**: 参数设置或市场环境不匹配

**解决方案**:
- 调整`confidence_threshold`（提高阈值可减少交易次数）
- 调整`analysis_frequency`（更频繁分析可捕捉更多机会）
- 微调技术指标参数
- 在不同市场环境下测试

### 问题4: 回测速度慢

**原因**: AI分析调用API需要时间

**解决方案**:
- 增大`analysis_frequency`（减少AI调用次数）
- 缩短回测周期
- 设置`use_ai=False`进行快速测试

## 📚 相关文档

- [AI_MACD_GUIDE.md](AI_MACD_GUIDE.md) - AI优化MACD策略
- [README.md](README.md) - 项目主文档
- [4H_TRADING_NOTES.md](4H_TRADING_NOTES.md) - 4小时交易说明

## 🚀 未来改进方向

1. **多数据源** - 整合新闻、社交媒体情绪
2. **历史记忆** - AI记住之前的分析和结果
3. **自适应学习** - 根据回测结果调整参数
4. **多资产支持** - 同时分析多个股票的关联性
5. **实时优化** - 动态调整置信度阈值

## 🎓 最佳实践

### 1. 渐进式测试

```
1. 短期测试（1个月） → 验证策略逻辑
2. 中期测试（3个月） → 评估稳定性
3. 长期测试（6-12个月） → 确认有效性
```

### 2. 参数敏感性分析

测试不同参数组合，找出最优配置:
- 置信度阈值: 0.65, 0.70, 0.75, 0.80
- 分析频率: 6, 12, 18, 24
- 技术指标周期: 快/慢组合

### 3. 对比测试

将AI情绪策略与其他策略对比:
- vs 纯MACD策略
- vs RSI策略
- vs AI MACD策略

### 4. 风险管理

- 设置合理的止损位（默认5%）
- 不要过度依赖单一信号
- 保持多样化投资组合
- 定期review AI的决策理由

---

**免责声明**: 本策略仅用于研究和学习目的。AI分析不构成投资建议。实际交易有风险，请谨慎使用。历史回测结果不代表未来表现。
