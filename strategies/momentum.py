"""
Advanced Momentum Strategy

高级动量策略
结合多个动量指标：ROC (Rate of Change)、ADX (Average Directional Index) 和成交量
"""

import backtrader as bt


class MomentumStrategy(bt.Strategy):
    """
    Advanced Momentum Strategy:
    - Uses Rate of Change (ROC) to identify momentum
    - Uses ADX to confirm trend strength
    - Uses volume to confirm trading signals
    - Buy when strong upward momentum is detected
    - Sell when momentum reverses or weakens

    高级动量策略：
    - 使用 ROC (变化率) 识别动量
    - 使用 ADX 确认趋势强度
    - 使用成交量确认交易信号
    - 检测到强劲上升动量时买入
    - 动量反转或减弱时卖出
    """

    params = (
        ('roc_period', 72),       # ROC period (12天 * 6 = 72个4小时周期)
        ('roc_threshold', 0),     # ROC threshold for signal / ROC信号阈值（不变）
        ('adx_period', 84),       # ADX period (14天 * 6 = 84个4小时周期)
        ('adx_threshold', 25),    # ADX threshold for trend strength / ADX趋势强度阈值（不变）
        ('ema_fast', 72),         # Fast EMA period (12天 * 6 = 72个4小时周期)
        ('ema_slow', 156),        # Slow EMA period (26天 * 6 = 156个4小时周期)
        ('volume_factor', 1.2),   # Volume factor for confirmation / 成交量确认因子（不变）
        ('printlog', True),       # Print trade logs / 打印交易日志
    )

    def __init__(self):
        """Initialize strategy indicators"""
        # Rate of Change (ROC) - measures momentum
        self.roc = bt.indicators.RateOfChange(
            self.data.close,
            period=self.params.roc_period
        )

        # Average Directional Index (ADX) - measures trend strength
        self.adx = bt.indicators.AverageDirectionalMovementIndex(
            self.data,
            period=self.params.adx_period
        )

        # Exponential Moving Averages for trend direction
        self.ema_fast = bt.indicators.ExponentialMovingAverage(
            self.data.close,
            period=self.params.ema_fast
        )
        self.ema_slow = bt.indicators.ExponentialMovingAverage(
            self.data.close,
            period=self.params.ema_slow
        )

        # EMA crossover
        self.ema_crossover = bt.indicators.CrossOver(self.ema_fast, self.ema_slow)

        # Volume indicator - Simple Moving Average of Volume
        self.volume_sma = bt.indicators.SimpleMovingAverage(
            self.data.volume,
            period=20
        )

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

        # Get current values
        roc = self.roc[0]
        adx = self.adx[0]
        volume = self.data.volume[0]
        volume_avg = self.volume_sma[0]

        # Check if we are in the market
        if not self.position:
            # Not in market, look for buy signal

            # Buy conditions:
            # 1. Positive momentum: ROC > threshold
            # 2. Strong trend: ADX > threshold
            # 3. EMA fast crosses above EMA slow (trend confirmation)
            # 4. Volume above average (volume confirmation)

            if (roc > self.params.roc_threshold and
                adx > self.params.adx_threshold and
                self.ema_crossover > 0 and
                volume > volume_avg * self.params.volume_factor):

                self.log(
                    f'BUY SIGNAL - ROC: {roc:.2f}, ADX: {adx:.2f}, '
                    f'EMA Fast: {self.ema_fast[0]:.2f}, EMA Slow: {self.ema_slow[0]:.2f}, '
                    f'Volume: {volume:.0f} (Avg: {volume_avg:.0f})'
                )
                # Buy with 95% of available cash
                cash = self.broker.get_cash()
                size = int((cash * 0.95) / self.data.close[0])
                self.order = self.buy(size=size)

        else:
            # In market, look for sell signals

            # Sell conditions:
            # 1. Negative momentum: ROC < 0 (momentum reversal)
            # 2. EMA fast crosses below EMA slow (trend reversal)
            # OR
            # 3. Weak trend: ADX drops below threshold

            if (roc < 0 or
                self.ema_crossover < 0 or
                adx < self.params.adx_threshold * 0.7):

                self.log(
                    f'SELL SIGNAL - ROC: {roc:.2f}, ADX: {adx:.2f}, '
                    f'EMA Fast: {self.ema_fast[0]:.2f}, EMA Slow: {self.ema_slow[0]:.2f}'
                )
                self.order = self.sell(size=self.position.size)

    def stop(self):
        """Called at the end of backtest"""
        self.log(
            f'(Momentum ROC={self.params.roc_period}, ADX={self.params.adx_period}) '
            f'Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )
