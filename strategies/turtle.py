"""
Turtle Trading Strategy

海龟交易策略
基于唐奇安通道（Donchian Channel）的突破系统
最著名的趋势跟踪策略之一
"""

import backtrader as bt


class TurtleStrategy(bt.Strategy):
    """
    Turtle Trading Strategy:
    - Based on Donchian Channel breakouts
    - Entry: When price breaks above the highest high of past N periods
    - Exit: When price breaks below the lowest low of past M periods
    - Position sizing: Risk-based (ATR)
    - Stop loss: 2 ATR below entry price

    海龟交易策略：
    - 基于唐奇安通道突破
    - 入场：价格突破过去N周期的最高点
    - 出场：价格跌破过去M周期的最低点
    - 仓位管理：基于风险（ATR）
    - 止损：入场价格下方2倍ATR
    """

    params = (
        ('entry_period', 120),    # Entry breakout period (20天 * 6 = 120个4小时周期)
        ('exit_period', 60),      # Exit breakout period (10天 * 6 = 60个4小时周期)
        ('atr_period', 84),       # ATR period (14天 * 6 = 84个4小时周期)
        ('risk_percent', 0.02),   # Risk per trade (2% of capital) / 每笔交易风险（不变）
        ('stop_atr', 2.0),        # Stop loss in ATR units / 止损ATR倍数（不变）
        ('printlog', True),       # Print trade logs / 打印交易日志
    )

    def __init__(self):
        """Initialize strategy indicators"""
        # Donchian Channel - Highest high and lowest low
        self.highest = bt.indicators.Highest(
            self.data.high,
            period=self.params.entry_period
        )
        self.lowest = bt.indicators.Lowest(
            self.data.low,
            period=self.params.exit_period
        )

        # ATR for volatility and position sizing
        self.atr = bt.indicators.AverageTrueRange(
            self.data,
            period=self.params.atr_period
        )

        # Track orders and stops
        self.order = None
        self.buy_price = None
        self.buy_comm = None
        self.stop_loss = None

    def notify_order(self, order):
        """Receive order notifications"""
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status in [order.Completed]:
            if order.isbuy():
                self.buy_price = order.executed.price
                self.buy_comm = order.executed.comm
                # Calculate stop loss
                self.stop_loss = self.buy_price - (self.params.stop_atr * self.atr[0])
                self.log(
                    f'BUY EXECUTED, Price: {order.executed.price:.2f}, '
                    f'Cost: {order.executed.value:.2f}, '
                    f'Comm: {order.executed.comm:.2f}, '
                    f'Stop Loss: {self.stop_loss:.2f}'
                )
            else:  # Sell
                self.log(
                    f'SELL EXECUTED, Price: {order.executed.price:.2f}, '
                    f'Cost: {order.executed.value:.2f}, '
                    f'Comm: {order.executed.comm:.2f}'
                )
                self.buy_price = None
                self.stop_loss = None

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')

        self.order = None

    def notify_trade(self, trade):
        """Receive trade notifications"""
        if not trade.isclosed:
            return

        self.log(f'OPERATION PROFIT, GROSS: {trade.pnl:.2f}, NET: {trade.pnlcomm:.2f}')

    def log(self, txt, dt=None):
        """Logging function"""
        if self.params.printlog:
            dt = dt or self.datas[0].datetime.date(0)
            print(f'{dt.isoformat()} {txt}')

    def calculate_position_size(self):
        """
        Calculate position size based on ATR and risk percentage
        Position Size = (Capital * Risk%) / (ATR * Stop ATR)
        """
        if self.atr[0] == 0:
            return 0

        capital = self.broker.getvalue()
        risk_amount = capital * self.params.risk_percent
        atr_value = self.atr[0]
        stop_distance = atr_value * self.params.stop_atr

        # Calculate shares based on risk
        size = int(risk_amount / stop_distance)

        # Ensure we don't exceed 95% of available cash
        cash = self.broker.get_cash()
        max_size = int((cash * 0.95) / self.data.close[0])

        return min(size, max_size)

    def next(self):
        """Execute strategy logic on each bar"""
        # Check if we have an order pending
        if self.order:
            return

        # Current price
        close = self.data.close[0]
        high = self.data.high[0]
        low = self.data.low[0]

        # Check if we are in the market
        if not self.position:
            # Not in market, look for entry signal

            # Buy signal: Price breaks above highest high of entry period
            if high >= self.highest[-1]:  # Use previous highest to avoid look-ahead bias
                size = self.calculate_position_size()
                if size > 0:
                    self.log(
                        f'BUY SIGNAL - Price: {close:.2f} >= Highest: {self.highest[-1]:.2f}, '
                        f'ATR: {self.atr[0]:.2f}, Size: {size}'
                    )
                    self.order = self.buy(size=size)

        else:
            # In market, look for exit signals

            # Exit signal 1: Price breaks below lowest low of exit period
            if low <= self.lowest[-1]:  # Use previous lowest to avoid look-ahead bias
                self.log(
                    f'EXIT SIGNAL (Breakout) - Price: {close:.2f} <= Lowest: {self.lowest[-1]:.2f}'
                )
                self.order = self.sell(size=self.position.size)

            # Exit signal 2: Stop loss hit
            elif self.stop_loss and close < self.stop_loss:
                self.log(
                    f'STOP LOSS HIT - Price: {close:.2f} < Stop: {self.stop_loss:.2f}'
                )
                self.order = self.sell(size=self.position.size)

    def stop(self):
        """Called at the end of backtest"""
        self.log(
            f'(Turtle Entry={self.params.entry_period}, Exit={self.params.exit_period}) '
            f'Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )
