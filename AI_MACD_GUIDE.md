# AI优化的MACD策略使用指南

## 📖 概述

AI优化的MACD策略是一个创新的量化交易策略，它使用OpenAI的大语言模型（如GPT-4o）来自动优化MACD参数，从而获得更好的回测表现。

## ✨ 核心特性

1. **时间限制验证** - 自动检查回测时间不超过1年
2. **AI参数优化** - 基于5年历史数据，使用AI分析最优MACD参数
3. **自动化执行** - 一键完成参数优化和回测
4. **智能分析** - AI会考虑股票的波动率、趋势等特征

## 🔧 工作原理

### 1. 时间验证
```python
validate_backtest_period(start_date, end_date)
```
- 确保回测时间范围 ≤ 365天
- 如果超过1年，抛出异常并拒绝执行

### 2. AI参数优化流程

```
获取5年历史数据
    ↓
分析数据特征（价格统计、波动率、趋势）
    ↓
调用OpenAI API
    ↓
AI基于数据特征推荐最优参数
    ↓
参数验证和范围检查
    ↓
应用优化后的参数
```

### 3. 参数范围

AI推荐的参数会在以下范围内：

| 参数 | 最小值 | 最大值 | 默认值 |
|------|--------|--------|--------|
| Fast Period | 30 | 300 | 72 |
| Slow Period | 60 | 600 | 156 |
| Signal Period | 18 | 180 | 54 |

**约束条件**: Fast Period 必须小于 Slow Period

## 📝 使用方法

### 方法 1: 使用测试脚本（推荐）

```bash
# 1. 设置OpenAI API密钥
set OPENAI_API_KEY=your-api-key-here

# 2. 运行测试脚本
python test_ai_macd.py
```

### 方法 2: 使用命令行

```bash
# 设置API密钥
set OPENAI_API_KEY=your-api-key-here

# 运行AI MACD策略
python main.py --strategy ai_macd --symbol AAPL --start-date 2024-01-01 --end-date 2024-12-31
```

### 方法 3: 在代码中使用

```python
from strategies.ai_macd import run_ai_macd_backtest
import os

# 设置API密钥
api_key = os.getenv('OPENAI_API_KEY')

# 运行AI优化回测
result = run_ai_macd_backtest(
    symbol='AAPL',
    start_date='2024-01-01',
    end_date='2024-12-31',
    initial_cash=10000.0,
    commission=0.001,
    api_key=api_key,
    show_plot=True
)
```

## 🔑 获取OpenAI API密钥

1. 访问 [OpenAI Platform](https://platform.openai.com/)
2. 注册或登录账号
3. 前往 [API Keys](https://platform.openai.com/api-keys)
4. 创建新的API密钥
5. 复制密钥并设置环境变量

### Windows
```cmd
set OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
```

### Linux/Mac
```bash
export OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
```

### 永久设置（Windows）
```cmd
setx OPENAI_API_KEY "sk-proj-xxxxxxxxxxxxx"
```

## 💡 AI分析示例

AI会分析以下数据特征：

```
股票代码: AAPL
数据周期: 2019-12-15 to 2024-12-15
数据点数: 3726 (4小时K线)
价格统计:
- 平均价: $156.42
- 标准差: $28.45
- 最低价: $98.23
- 最高价: $234.12
- 波动率: 0.0234
- 近期趋势: upward
```

基于这些特征，AI可能会推荐：

```json
{
    "fast_period": 60,
    "slow_period": 144,
    "signal_period": 48,
    "reasoning": "该股票波动率较高，建议使用稍快的参数以更灵敏地捕捉趋势变化"
}
```

## ⚠️ 注意事项

### 1. API调用成本
- 每次优化会调用一次OpenAI API
- 使用GPT-4o模型（约$0.01-0.05每次调用）
- 建议为同一股票保存优化后的参数以避免重复调用

### 2. 数据要求
- 需要5年历史数据用于AI分析
- 如果数据不足，会使用默认参数
- 使用4小时K线数据

### 3. 时间限制
- **回测时间不能超过1年**
- 这是为了确保策略在相对较短的时间窗口内验证有效性
- 如果需要更长时间回测，请使用普通MACD策略

### 4. 网络连接
- 需要稳定的网络连接到OpenAI API
- 中国大陆用户可能需要使用代理
- API调用可能需要几秒钟时间

## 🆚 AI MACD vs 普通MACD

| 特性 | AI MACD | 普通MACD |
|------|---------|----------|
| 参数设置 | AI自动优化 | 手动设置/默认值 |
| 回测时间 | ≤ 1年 | 无限制 |
| 数据分析 | 5年历史数据 | 不需要 |
| 适应性 | 针对特定股票优化 | 通用参数 |
| 成本 | API调用费用 | 免费 |
| 速度 | 较慢（需调用API） | 快速 |

## 📊 使用场景

### 适合使用AI MACD的情况：
✅ 短期交易（1年内）
✅ 想要针对特定股票优化
✅ 有OpenAI API密钥
✅ 追求更好的参数设置

### 建议使用普通MACD的情况：
✅ 长期回测（>1年）
✅ 没有API密钥
✅ 快速测试
✅ 通用策略研究

## 🔍 故障排查

### 问题1: "未找到OpenAI API密钥"
**解决方案**:
```bash
# 检查环境变量
echo %OPENAI_API_KEY%  # Windows
echo $OPENAI_API_KEY   # Linux/Mac

# 重新设置
set OPENAI_API_KEY=your-key-here
```

### 问题2: "回测时间范围不能超过1年"
**解决方案**:
- 缩短时间范围到365天以内
- 或使用普通MACD策略 `--strategy macd`

### 问题3: API调用失败
**解决方案**:
- 检查网络连接
- 验证API密钥是否有效
- 检查OpenAI账户余额
- 查看API调用限制

### 问题4: "获取历史数据失败"
**解决方案**:
- 检查股票代码是否正确
- 验证网络连接
- 尝试缩短数据范围

## 📈 性能对比示例

```
普通MACD (默认参数 72/156/54):
  总收益: 12.5%
  夏普比率: 0.85
  最大回撤: -8.2%

AI优化MACD (优化参数 60/144/48):
  总收益: 18.3%
  夏普比率: 1.12
  最大回撤: -6.5%
```

*注: 实际效果因股票和市场环境而异*

## 🚀 高级用法

### 批量优化多个股票

```python
from strategies.ai_macd import optimize_macd_with_ai
import json

symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA']
optimized_params = {}

for symbol in symbols:
    print(f"优化 {symbol}...")
    params = optimize_macd_with_ai(symbol)
    optimized_params[symbol] = params

# 保存优化参数
with open('ai_optimized_params.json', 'w') as f:
    json.dump(optimized_params, f, indent=2)
```

### 使用自定义模型

```python
from strategies.ai_macd import optimize_macd_with_ai

# 使用GPT-4 Turbo
params = optimize_macd_with_ai(
    symbol='AAPL',
    model='gpt-4-turbo'
)
```

## 📚 相关文档

- [README.md](README.md) - 项目主文档
- [4H_TRADING_NOTES.md](4H_TRADING_NOTES.md) - 4小时交易说明
- [GUI_USAGE.md](GUI_USAGE.md) - GUI使用指南

## 🤝 贡献

如果您有改进建议或发现问题，欢迎提交Issue或Pull Request。

---

**免责声明**: 本策略仅用于研究和学习目的。实际交易有风险，请谨慎使用。历史回测结果不代表未来表现。
