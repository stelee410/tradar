# MACD Trading Strategy

A Python-based MACD (Moving Average Convergence Divergence) trading strategy with backtesting capabilities.

## 项目结构

项目已重构为模块化结构：

- **`data_provider.py`** - 数据获取模块，负责从 Yahoo Finance 获取股票数据
- **`strategies/`** - 策略模块包
  - **`strategies/__init__.py`** - 策略包初始化文件
  - **`strategies/macd.py`** - MACD 交易策略实现
- **`backtest.py`** - 回测引擎模块，负责运行回测和性能分析
- **`main.py`** - 主入口文件，用于运行回测
- **`macd_strategy.py`** - 向后兼容文件（已重构）

### 添加新策略

要添加新策略，只需在 `strategies/` 文件夹中创建新的策略文件，例如：
- `strategies/rsi.py` - RSI 策略
- `strategies/ma.py` - 移动平均策略

然后在 `strategies/__init__.py` 中导入并导出新策略。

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

### 方式 1: 使用新的主入口文件（推荐）
```bash
python main.py
```

### 方式 2: 使用向后兼容文件
```bash
python macd_strategy.py
```

### 方式 3: 在代码中使用模块
```python
from strategies import MACDStrategy
from backtest import run_backtest

# 运行回测
run_backtest(
    strategy_class=MACDStrategy,
    symbol='AAPL',
    start_date='2020-01-01',
    end_date='2024-12-31',
    initial_cash=10000.0,
    commission=0.001
)
```

### Customize Parameters

Edit `main.py` to modify:
- **Symbol**: Change `symbol='AAPL'` to any stock ticker
- **Date Range**: Modify `start_date` and `end_date`
- **Initial Capital**: Adjust `initial_cash` parameter
- **Commission**: Set `commission` rate (default 0.1%)

## Strategy Details

**Buy Signal**: MACD line crosses above signal line (bullish crossover)
**Sell Signal**: MACD line crosses below signal line (bearish crossover)

**MACD Parameters**:
- Fast EMA: 12 periods
- Slow EMA: 26 periods
- Signal Line: 9 periods

## Performance Metrics

The backtest provides:
- Total return and final portfolio value
- Sharpe ratio
- Maximum drawdown
- Win rate and trade statistics
- Visual charts with indicators
