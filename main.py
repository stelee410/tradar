"""
主入口文件
用于运行交易策略回测
"""

from strategies import MACDStrategy
from backtest import run_backtest


if __name__ == '__main__':
    # 运行 MACD 策略回测
    run_backtest(
        strategy_class=MACDStrategy,
        symbol='AAPL',
        start_date='2020-01-01',
        end_date='2024-12-31',
        initial_cash=10000.0,
        commission=0.001,
        plot=True
    )

