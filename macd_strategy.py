"""
MACD Trading Strategy (向后兼容文件)

此文件已重构为模块化结构：
- strategies.py: 策略实现
- data_provider.py: 数据获取
- backtest.py: 回测引擎
- main.py: 主入口

为了保持向后兼容，此文件重新导出新模块的功能
"""

# 从新模块导入
from strategies import MACDStrategy
from backtest import run_backtest

# 导出以便向后兼容
__all__ = ['MACDStrategy', 'run_backtest']
