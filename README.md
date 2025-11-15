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
- **`backtest.py`** - 回测引擎模块，负责运行回测和性能分析
- **`main.py`** - 主入口文件，用于运行回测
- **`macd_strategy.py`** - 向后兼容文件（已重构）

### 添加新策略

要添加新策略，只需在 `strategies/` 文件夹中创建新的策略文件，例如：
- `strategies/bollinger.py` - 布林带策略
- `strategies/ema.py` - 指数移动平均策略

然后在 `strategies/__init__.py` 中导入并导出新策略，并在 `main.py` 的 `STRATEGIES` 字典中添加映射。

## Features

- MACD-based trading signals (bullish/bearish crossovers)
- Automatic data fetching using Yahoo Finance
- Comprehensive backtesting with performance metrics
- Visual charts showing strategy performance
- Daily trading strategy
- 模块化设计，易于扩展和维护

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### 方式 1: 使用命令行参数（推荐）

```bash
# 运行 MACD 策略（默认）
python main.py --strategy macd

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

### 方式 2: 使用向后兼容文件
```bash
python macd_strategy.py
```

### 方式 3: 在代码中使用模块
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

### MACD Strategy
**买入信号**: MACD 线上穿信号线（看涨交叉）  
**卖出信号**: MACD 线下穿信号线（看跌交叉）

**参数**:
- Fast EMA: 12 周期
- Slow EMA: 26 周期
- Signal Line: 9 周期

### RSI Strategy
**买入信号**: RSI < 30（超卖）  
**卖出信号**: RSI > 70（超买）

**参数**:
- Period: 14 周期
- Oversold: 30（超卖阈值）
- Overbought: 70（超买阈值）

### MA Strategy
**买入信号**: 短期均线上穿长期均线（黄金交叉）  
**卖出信号**: 短期均线下穿长期均线（死亡交叉）

**参数**:
- Fast Period: 10 周期（短期均线）
- Slow Period: 30 周期（长期均线）

## Performance Metrics

The backtest provides:
- Total return and final portfolio value
- Sharpe ratio
- Maximum drawdown
- Win rate and trade statistics
- Visual charts with indicators
