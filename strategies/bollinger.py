"""
Bollinger Bands Mean Reversion Strategy

布林带均值回归策略
当价格触及下轨时买入（超卖），触及上轨时卖出（超买）
"""

import backtrader as bt


class BollingerBandsStrategy(bt.Strategy):
    """
    Bollinger Bands Mean Reversion Strategy:
    - Buy when price closes below lower band (oversold condition)
    - Sell when price closes above upper band (overbought condition)

    布林带均值回归策略：
    - 当价格收盘低于下轨时买入（超卖状态）
    - 当价格收盘高于上轨时卖出（超买状态）
    """

    params = (
        ('period', 120),          # Bollinger Bands period (20天 * 6 = 120个4小时周期)
        ('devfactor', 2.0),       # Standard deviation factor / 标准差倍数（不变）
        ('printlog', True),       # Print trade logs / 打印交易日志
    )

    def __init__(self):
        """Initialize strategy indicators"""
        # Bollinger Bands indicator
        self.bband = bt.indicators.BollingerBands(
            self.data.close,
            period=self.params.period,
            devfactor=self.params.devfactor
        )

        # Track individual band lines
        self.top_band = self.bband.top
        self.mid_band = self.bband.mid
        self.bot_band = self.bband.bot

        # Track orders
        self.order = None
        self.buy_price = None
        self.buy_comm = None

    def notify_order(self, order):
        """Receive order notifications"""
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status in [order.Completed]:
            if order.isbuy():
                self.buy_price = order.executed.price
                self.buy_comm = order.executed.comm
                self.log(
                    f'BUY EXECUTED, Price: {order.executed.price:.2f}, '
                    f'Cost: {order.executed.value:.2f}, '
                    f'Comm: {order.executed.comm:.2f}'
                )
            else:  # Sell
                self.log(
                    f'SELL EXECUTED, Price: {order.executed.price:.2f}, '
                    f'Cost: {order.executed.value:.2f}, '
                    f'Comm: {order.executed.comm:.2f}'
                )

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

    def next(self):
        """Execute strategy logic on each bar"""
        # Check if we have an order pending
        if self.order:
            return

        # Current price and bands
        close = self.data.close[0]
        top = self.top_band[0]
        mid = self.mid_band[0]
        bot = self.bot_band[0]

        # Check if we are in the market
        if not self.position:
            # Not in market, look for buy signal
            # Buy when price closes below lower band (oversold)
            if close < bot:
                self.log(
                    f'BUY SIGNAL - Price: {close:.2f}, Lower Band: {bot:.2f}, '
                    f'Middle: {mid:.2f}, Upper: {top:.2f}'
                )
                # Buy with 95% of available cash
                cash = self.broker.get_cash()
                size = int((cash * 0.95) / close)
                self.order = self.buy(size=size)
        else:
            # In market, look for sell signals
            # Sell when price closes above upper band (overbought)
            if close > top:
                self.log(
                    f'SELL SIGNAL - Price: {close:.2f}, Upper Band: {top:.2f}, '
                    f'Middle: {mid:.2f}, Lower: {bot:.2f}'
                )
                self.order = self.sell(size=self.position.size)
            # Alternative exit: when price crosses back to middle band
            elif close > mid and self.buy_price and close > self.buy_price:
                self.log(
                    f'TAKE PROFIT - Price: {close:.2f}, Middle Band: {mid:.2f}, '
                    f'Entry: {self.buy_price:.2f}'
                )
                self.order = self.sell(size=self.position.size)

    def stop(self):
        """Called at the end of backtest"""
        self.log(
            f'(BB Period {self.params.period}, Dev {self.params.devfactor}) '
            f'Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )
