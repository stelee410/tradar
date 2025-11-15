# MACD Trading Strategy

A Python-based MACD (Moving Average Convergence Divergence) trading strategy with backtesting capabilities.

## 项目结构

项目已重构为模块化结构：

- **`data_provider.py`** - 数据获取模块，负责从 Yahoo Finance 获取股票数据
- **`strategies/`** - 策略模块包
  - **`strategies/__init__.py`** - 策略包初始化文件
  - **`strategies/macd.py`** - MACD 交易策略实现
  - **`strategies/rsi.py`** - RSI 交易策略实现
  - **`strategies/ma.py`** - MA（移动平均）交易策略实现
  - **`strategies/bollinger.py`** - 布林带均值回归策略
  - **`strategies/dual_thrust.py`** - 双轨突破策略
  - **`strategies/momentum.py`** - 高级动量策略
  - **`strategies/turtle.py`** - 海龟交易策略
  - **`strategies/ai_macd.py`** - 🤖 AI优化的MACD策略（使用大模型优化参数）
  - **`strategies/ai_sentiment.py`** - 🧠 AI情绪分析策略（使用大模型分析市场情绪）
- **`backtest.py`** - 回测引擎模块，负责运行回测和性能分析
- **`main.py`** - 主入口文件，用于运行回测（命令行）
- **`gui.py`** - 高级GUI界面，支持动态策略参数调整
- **`gui_legacy.py`** - 基础GUI界面（备份）
- **`macd_strategy.py`** - 向后兼容文件（已重构）

### 添加新策略

要添加新策略，只需在 `strategies/` 文件夹中创建新的策略文件，例如：
- `strategies/bollinger.py` - 布林带策略
- `strategies/ema.py` - 指数移动平均策略

然后在 `strategies/__init__.py` 中导入并导出新策略，并在 `main.py` 的 `STRATEGIES` 字典中添加映射。

## Features

- **9种交易策略**：
  - 7种经典策略：MACD、RSI、MA、Bollinger Bands、Dual Thrust、Momentum、Turtle
  - 🤖 **AI MACD策略**：使用大模型（GPT-4o）自动优化MACD参数
  - 🧠 **AI情绪策略**：使用大模型实时分析市场情绪，智能生成交易信号
- **4小时K线交易** - 更高频率，更多交易机会
- **AI参数优化** - 基于历史数据，智能推荐最优策略参数
- **AI情绪分析** - 综合技术指标，动态判断市场情绪，提供置信度评分
- Automatic data fetching using Yahoo Finance
- Comprehensive backtesting with performance metrics
- Visual charts showing strategy performance
- 模块化设计，易于扩展和维护
- **GUI界面，简单易用**
- 基于GitHub顶级量化交易策略研究实现

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. (可选) 如果要使用AI优化策略，设置OpenAI API密钥:
```bash
# Windows
set OPENAI_API_KEY=your-api-key-here

# Linux/Mac
export OPENAI_API_KEY=your-api-key-here
```

## Usage

### 🤖 方式 0: 使用AI优化的MACD策略（新功能！）

```bash
# 1. 设置API密钥（必需）
set OPENAI_API_KEY=your-api-key-here

# 2. 运行测试脚本
python test_ai_macd.py

# 或使用命令行
python main.py --strategy ai_macd --symbol AAPL --start-date 2024-01-01 --end-date 2024-12-31
```

**特性**：
- ✅ 自动验证回测时间不超过1年
- ✅ 基于5年历史数据分析股票特征
- ✅ AI智能推荐最优MACD参数（fast/slow/signal）
- ✅ 一键完成优化和回测

**详细说明**: 查看 [AI_MACD_GUIDE.md](AI_MACD_GUIDE.md)

---

### 方式 1: 使用GUI界面（最简单，推荐）

```bash
python gui.py
```

**强大功能**：
- ✨ 动态策略参数调整 - 每个策略都可以自定义参数
- ✨ 参数保存和加载 - 按股票代码保存/加载参数配置
- ✨ 参数范围限制和说明 - 避免无效参数
- ✨ 一键重置为默认值 - 快速恢复标准配置
- ✨ 实时参数验证 - 输入即时检查
- ✨ 可滚动参数面板 - 支持多参数策略
- ✨ 左右分栏布局 - 基本参数与策略参数分开显示
- 🤖 **AI优化策略** - 支持AI MACD，自动优化参数并显示在输出面板

**使用步骤**：

**左侧面板（基本参数）**：
1. 在"Strategy"下拉菜单中选择交易策略（9种策略可选，包括2种AI策略）
2. 输入股票代码（如 AAPL, MSFT, GOOGL）
3. 设置开始和结束日期（格式：YYYY-MM-DD）
4. 设置初始资金和佣金率（可选）
5. 勾选"Show Chart"以显示图表

**右侧面板（策略参数）**：
6. 根据需要调整策略参数（每个策略有不同的可调参数）
   - 🤖 **AI MACD策略**：无需手动输入参数，AI会自动优化
   - 🧠 **AI情绪策略**：可调整技术指标和AI分析频率
   - 其他经典策略：可手动调整所有参数
7. 参数管理：
   - 点击"Save Params"保存当前参数配置
   - 点击"Load Params"加载已保存的参数
   - 点击"Reset to Defaults"恢复默认参数

**底部区域**：
8. 点击"Run Backtest"按钮开始回测
9. 在输出区域查看详细回测结果

**参数保存机制**：
- 参数以JSON格式保存在 `parameters/` 目录
- 文件名格式：`{股票代码}_{策略名}.json`
- 每个股票的每个策略都可以保存独立的参数配置

**示例参数调整**：
- MACD策略：调整快速/慢速EMA周期（如 60/120 vs 72/156）
- RSI策略：调整超买超卖阈值（如 25/75 vs 30/70）
- Turtle策略：调整入场/出场周期和风险百分比

**重要说明**：
- 📊 系统使用 **4小时K线数据** 进行交易
- 🔢 所有参数已调整为4小时时间框架（日线参数 × 6）
- 详细说明请查看 [4H_TRADING_NOTES.md](4H_TRADING_NOTES.md)

详细使用说明请查看 [GUI_USAGE.md](GUI_USAGE.md)

**可用策略**：
- MACD Strategy - MACD指标交叉策略
- RSI Strategy - RSI超买超卖策略
- MA Strategy - 移动平均交叉策略
- Bollinger Bands Strategy - 布林带均值回归策略
- Dual Thrust Strategy - 双轨突破策略
- Momentum Strategy - 高级动量策略
- Turtle Strategy - 海龟交易策略
- 🤖 AI MACD Strategy - AI优化的MACD策略（自动优化参数）
- 🧠 AI Sentiment Strategy - AI情绪分析策略（实时分析市场情绪）

**快捷键**：
- `Enter` - 运行回测
- `Escape` - 退出程序

### 方式 2: 使用命令行参数

```bash
# 运行 MACD 策略（默认）
python main.py --strategy macd

# 运行 AI 优化的 MACD 策略
python main.py --strategy ai_macd --start-date 2024-01-01 --end-date 2024-12-31

# 运行 RSI 策略
python main.py --strategy rsi

# 运行 MA 策略
python main.py --strategy ma

# 指定股票代码
python main.py --strategy rsi --symbol MSFT

# 自定义日期范围
python main.py --strategy ma --start-date 2021-01-01 --end-date 2023-12-31

# 自定义初始资金和佣金
python main.py --strategy macd --initial-cash 50000 --commission 0.002

# 不绘制图表
python main.py --strategy rsi --no-plot

# 查看所有可用参数
python main.py --help
```

### 方式 3: 使用向后兼容文件
```bash
python macd_strategy.py
```

### 方式 4: 在代码中使用模块
```python
from strategies import MACDStrategy, RSIStrategy, MAStrategy
from backtest import run_backtest

# 运行 MACD 策略回测
run_backtest(
    strategy_class=MACDStrategy,
    symbol='AAPL',
    start_date='2020-01-01',
    end_date='2024-12-31',
    initial_cash=10000.0,
    commission=0.001
)

# 运行 RSI 策略回测
run_backtest(
    strategy_class=RSIStrategy,
    symbol='AAPL',
    start_date='2020-01-01',
    end_date='2024-12-31'
)

# 运行 MA 策略回测
run_backtest(
    strategy_class=MAStrategy,
    symbol='AAPL',
    start_date='2020-01-01',
    end_date='2024-12-31'
)
```

## Strategy Details

### 1. MACD Strategy (MACD指标策略)
**买入信号**: MACD 线上穿信号线（看涨交叉）
**卖出信号**: MACD 线下穿信号线（看跌交叉）

**参数**:
- Fast EMA: 12 周期
- Slow EMA: 26 周期
- Signal Line: 9 周期

**适用场景**: 趋势跟踪，适合有明显趋势的市场

---

### 2. RSI Strategy (RSI超买超卖策略)
**买入信号**: RSI < 30（超卖）
**卖出信号**: RSI > 70（超买）

**参数**:
- Period: 14 周期
- Oversold: 30（超卖阈值）
- Overbought: 70（超买阈值）

**适用场景**: 震荡市场，价格在一定区间内波动

---

### 3. MA Strategy (移动平均交叉策略)
**买入信号**: 短期均线上穿长期均线（黄金交叉）
**卖出信号**: 短期均线下穿长期均线（死亡交叉）

**参数**:
- Fast Period: 10 周期（短期均线）
- Slow Period: 30 周期（长期均线）

**适用场景**: 中长期趋势交易

---

### 4. Bollinger Bands Strategy (布林带均值回归策略)
**买入信号**: 价格触及或跌破下轨（超卖）
**卖出信号**: 价格触及或突破上轨（超买）

**参数**:
- Period: 20 周期
- Standard Deviation: 2.0 倍标准差

**策略逻辑**:
- 布林带由中轨（20日移动平均）和上下轨（±2倍标准差）组成
- 价格在下轨附近为超卖，倾向回归中轨
- 价格在上轨附近为超买，倾向回落

**适用场景**: 均值回归市场，适合横盘震荡行情

---

### 5. Dual Thrust Strategy (双轨突破策略)
**买入信号**: 价格突破上阈值
**卖出信号**: 价格跌破下阈值

**参数**:
- Lookback: 4 天
- k1: 0.5（上阈值系数）
- k2: 0.5（下阈值系数）

**策略逻辑**:
- 基于前N天的价格范围计算上下阈值
- Range = max(HH - LC, HC - LL)
- Upper = Open + k1 × Range
- Lower = Open - k2 × Range

**适用场景**: 突破交易，适合波动较大的市场

---

### 6. Momentum Strategy (高级动量策略)
**买入信号**:
- ROC > 0（正动量）
- ADX > 25（强趋势）
- 快速EMA上穿慢速EMA
- 成交量 > 平均成交量 × 1.2

**卖出信号**:
- ROC < 0（动量反转）
- 快速EMA下穿慢速EMA
- ADX < 17.5（趋势减弱）

**参数**:
- ROC Period: 12
- ADX Period: 14
- Fast EMA: 12
- Slow EMA: 26

**策略逻辑**:
- 综合多个动量指标确认信号
- ROC衡量价格变化率
- ADX衡量趋势强度
- 成交量确认市场参与度

**适用场景**: 强趋势市场，需要多重确认的谨慎交易

---

### 7. Turtle Strategy (海龟交易策略)
**买入信号**: 价格突破过去20日最高价
**卖出信号**:
- 价格跌破过去10日最低价
- 止损：入场价 - 2×ATR

**参数**:
- Entry Period: 20（入场突破周期）
- Exit Period: 10（出场突破周期）
- ATR Period: 14
- Stop Loss: 2 × ATR

**策略逻辑**:
- 唐奇安通道突破系统
- 基于ATR的动态止损
- 基于风险的仓位管理（每笔2%风险）

**适用场景**: 经典趋势跟踪策略，适合各类市场，强调风险管理

## Performance Metrics

The backtest provides:
- Total return and final portfolio value
- Sharpe ratio
- Maximum drawdown
- Win rate and trade statistics
- Visual charts with indicators
