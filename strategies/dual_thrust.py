"""
Dual Thrust Strategy

双轨突破策略
基于前N天的价格范围设置上下阈值，突破阈值时进行交易
"""

import backtrader as bt


class DualThrustStrategy(bt.Strategy):
    """
    Dual Thrust Breakout Strategy:
    - Calculates upper and lower thresholds based on recent price ranges
    - Buy when price breaks above upper threshold
    - Sell when price breaks below lower threshold
    - Day trading strategy - closes all positions at market close

    双轨突破策略：
    - 基于近期价格范围计算上下阈值
    - 价格突破上阈值时买入
    - 价格跌破下阈值时卖出
    - 日内交易策略 - 收盘前平仓所有持仓
    """

    params = (
        ('lookback', 24),         # Number of 4h periods to look back (4天 * 6 = 24个4小时周期)
        ('k1', 0.5),              # Upper threshold coefficient / 上阈值系数（不变）
        ('k2', 0.5),              # Lower threshold coefficient / 下阈值系数（不变）
        ('printlog', True),       # Print trade logs / 打印交易日志
    )

    def __init__(self):
        """Initialize strategy indicators"""
        # Track orders
        self.order = None
        self.buy_price = None
        self.buy_comm = None

        # Track daily thresholds
        self.upper_threshold = None
        self.lower_threshold = None
        self.range_high = None
        self.range_low = None

        # Track previous day's data for threshold calculation
        self.prev_high = bt.indicators.Highest(self.data.high(-1), period=self.params.lookback)
        self.prev_low = bt.indicators.Lowest(self.data.low(-1), period=self.params.lookback)
        self.prev_close = self.data.close(-1)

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

    def calculate_thresholds(self):
        """
        Calculate upper and lower thresholds based on Dual Thrust formula

        HH = Highest high of previous N days
        HC = Highest close of previous N days
        LL = Lowest low of previous N days
        LC = Lowest close of previous N days

        Range = max(HH - LC, HC - LL)
        Upper Threshold = Open + k1 * Range
        Lower Threshold = Open - k2 * Range
        """
        # Get the highest high and lowest low from lookback period
        hh = self.prev_high[0]
        ll = self.prev_low[0]
        prev_close = self.prev_close[0]

        # For HC and LC, we approximate with close values
        # In a more sophisticated version, you'd track these separately
        hc = max(self.prev_close[0], self.prev_close[-1]) if len(self) > 1 else prev_close
        lc = min(self.prev_close[0], self.prev_close[-1]) if len(self) > 1 else prev_close

        # Calculate range
        range1 = hh - lc
        range2 = hc - ll
        self.range_high = max(range1, range2)

        # Today's open price
        open_price = self.data.open[0]

        # Calculate thresholds
        self.upper_threshold = open_price + self.params.k1 * self.range_high
        self.lower_threshold = open_price - self.params.k2 * self.range_high

    def next(self):
        """Execute strategy logic on each bar"""
        # Skip if not enough data
        if len(self) < self.params.lookback + 1:
            return

        # Calculate thresholds
        self.calculate_thresholds()

        # Check if we have an order pending
        if self.order:
            return

        # Current price
        close = self.data.close[0]

        # Check if we are in the market
        if not self.position:
            # Not in market, look for breakout signals

            # Buy signal: price breaks above upper threshold
            if close > self.upper_threshold:
                self.log(
                    f'BUY SIGNAL - Price: {close:.2f} > Upper Threshold: {self.upper_threshold:.2f}'
                )
                # Buy with 95% of available cash
                cash = self.broker.get_cash()
                size = int((cash * 0.95) / close)
                self.order = self.buy(size=size)

            # Short signal: price breaks below lower threshold
            # Note: For long-only strategy, we skip this
            # Uncomment if broker supports short selling
            # elif close < self.lower_threshold:
            #     self.log(
            #         f'SHORT SIGNAL - Price: {close:.2f} < Lower Threshold: {self.lower_threshold:.2f}'
            #     )
            #     cash = self.broker.get_cash()
            #     size = int((cash * 0.95) / close)
            #     self.order = self.sell(size=size)

        else:
            # In market, look for exit signals

            # Exit long position if price breaks below lower threshold
            if self.position.size > 0:
                if close < self.lower_threshold:
                    self.log(
                        f'EXIT LONG - Price: {close:.2f} < Lower Threshold: {self.lower_threshold:.2f}'
                    )
                    self.order = self.sell(size=self.position.size)

            # Exit short position if price breaks above upper threshold
            # Uncomment if using short selling
            # elif self.position.size < 0:
            #     if close > self.upper_threshold:
            #         self.log(
            #             f'EXIT SHORT - Price: {close:.2f} > Upper Threshold: {self.upper_threshold:.2f}'
            #         )
            #         self.order = self.buy(size=abs(self.position.size))

    def stop(self):
        """Called at the end of backtest"""
        self.log(
            f'(Dual Thrust Lookback {self.params.lookback}, k1={self.params.k1}, k2={self.params.k2}) '
            f'Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )
