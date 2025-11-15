"""
RSI 交易策略
基于相对强弱指标的交易策略
"""

import backtrader as bt


class RSIStrategy(bt.Strategy):
    """
    RSI 交易策略:
    - 买入信号：RSI < 超卖阈值（默认 30），表示超卖
    - 卖出信号：RSI > 超买阈值（默认 70），表示超买
    """
    
    params = (
        ('period', 84),           # RSI 周期 (14天 * 6 = 84个4小时周期)
        ('oversold', 30),         # 超卖阈值（不变）
        ('overbought', 70),       # 超买阈值（不变）
        ('printlog', True),       # 是否打印交易日志
    )
    
    def __init__(self):
        """初始化策略指标"""
        # RSI 指标
        self.rsi = bt.indicators.RSI(
            self.data.close,
            period=self.params.period
        )
        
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
            # 未持仓，寻找买入信号（RSI < 超卖阈值）
            if self.rsi[0] < self.params.oversold:
                self.log(
                    f'BUY SIGNAL, RSI: {self.rsi[0]:.2f} '
                    f'(Oversold < {self.params.oversold})'
                )
                # 使用 95% 的可用资金买入
                cash = self.broker.get_cash()
                size = int((cash * 0.95) / self.data.close[0])
                self.order = self.buy(size=size)
        else:
            # 已持仓，寻找卖出信号（RSI > 超买阈值）
            if self.rsi[0] > self.params.overbought:
                self.log(
                    f'SELL SIGNAL, RSI: {self.rsi[0]:.2f} '
                    f'(Overbought > {self.params.overbought})'
                )
                self.order = self.sell(size=self.position.size)
    
    def stop(self):
        """回测结束时调用"""
        self.log(
            f'(RSI Period {self.params.period}, '
            f'Oversold {self.params.oversold}, '
            f'Overbought {self.params.overbought}) '
            f'Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )

