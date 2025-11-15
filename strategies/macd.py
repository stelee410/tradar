"""
MACD 交易策略
基于移动平均收敛散度指标的交易策略
"""

import backtrader as bt


class MACDStrategy(bt.Strategy):
    """
    MACD 交易策略:
    - 买入信号：MACD 线上穿信号线（看涨交叉）
    - 卖出信号：MACD 线下穿信号线（看跌交叉）
    """
    
    params = (
        ('fast_period', 72),      # 快速 EMA 周期 (12天 * 6 = 72个4小时周期)
        ('slow_period', 156),     # 慢速 EMA 周期 (26天 * 6 = 156个4小时周期)
        ('signal_period', 54),    # 信号线周期 (9天 * 6 = 54个4小时周期)
        ('printlog', True),       # 是否打印交易日志
    )
    
    def __init__(self):
        """初始化策略指标"""
        # MACD 指标
        self.macd = bt.indicators.MACD(
            self.data.close,
            period_me1=self.params.fast_period,
            period_me2=self.params.slow_period,
            period_signal=self.params.signal_period
        )
        
        # 跟踪交叉信号
        self.crossover = bt.indicators.CrossOver(self.macd.macd, self.macd.signal)
        
        # 跟踪订单
        self.order = None
        self.buy_price = None
        self.buy_comm = None
    
    def notify_order(self, order):
        """接收订单通知"""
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
            else:  # 卖出
                self.log(
                    f'SELL EXECUTED, Price: {order.executed.price:.2f}, '
                    f'Cost: {order.executed.value:.2f}, '
                    f'Comm: {order.executed.comm:.2f}'
                )
        
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')
        
        self.order = None
    
    def notify_trade(self, trade):
        """接收交易通知"""
        if not trade.isclosed:
            return
        
        self.log(f'OPERATION PROFIT, GROSS: {trade.pnl:.2f}, NET: {trade.pnlcomm:.2f}')
    
    def log(self, txt, dt=None):
        """日志记录函数"""
        if self.params.printlog:
            dt = dt or self.datas[0].datetime.date(0)
            print(f'{dt.isoformat()} {txt}')
    
    def next(self):
        """在每个 bar 上执行策略逻辑"""
        # 检查是否有待处理的订单
        if self.order:
            return
        
        # 检查是否持仓
        if not self.position:
            # 未持仓，寻找买入信号
            if self.crossover > 0:  # MACD 线上穿信号线
                self.log(
                    f'BUY SIGNAL, MACD: {self.macd.macd[0]:.4f}, '
                    f'Signal: {self.macd.signal[0]:.4f}'
                )
                # 使用 95% 的可用资金买入
                cash = self.broker.get_cash()
                size = int((cash * 0.95) / self.data.close[0])
                self.order = self.buy(size=size)
        else:
            # 已持仓，寻找卖出信号
            if self.crossover < 0:  # MACD 线下穿信号线
                self.log(
                    f'SELL SIGNAL, MACD: {self.macd.macd[0]:.4f}, '
                    f'Signal: {self.macd.signal[0]:.4f}'
                )
                self.order = self.sell(size=self.position.size)
    
    def stop(self):
        """回测结束时调用"""
        self.log(
            f'(MACD Period {self.params.fast_period}/{self.params.slow_period}/'
            f'{self.params.signal_period}) '
            f'Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )

