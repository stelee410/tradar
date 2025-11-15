"""
MA 交易策略
基于移动平均线交叉的交易策略
"""

import backtrader as bt


class MAStrategy(bt.Strategy):
    """
    MA 交易策略（移动平均线交叉）:
    - 买入信号：短期均线上穿长期均线（黄金交叉）
    - 卖出信号：短期均线下穿长期均线（死亡交叉）
    """
    
    params = (
        ('fast_period', 60),      # 短期均线周期 (10天 * 6 = 60个4小时周期)
        ('slow_period', 180),     # 长期均线周期 (30天 * 6 = 180个4小时周期)
        ('printlog', True),       # 是否打印交易日志
    )
    
    def __init__(self):
        """初始化策略指标"""
        # 移动平均线
        self.fast_ma = bt.indicators.SMA(
            self.data.close,
            period=self.params.fast_period
        )
        
        self.slow_ma = bt.indicators.SMA(
            self.data.close,
            period=self.params.slow_period
        )
        
        # 跟踪交叉信号
        self.crossover = bt.indicators.CrossOver(self.fast_ma, self.slow_ma)
        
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
            # 未持仓，寻找买入信号（短期均线上穿长期均线）
            if self.crossover > 0:
                self.log(
                    f'BUY SIGNAL, Fast MA: {self.fast_ma[0]:.2f}, '
                    f'Slow MA: {self.slow_ma[0]:.2f} '
                    f'(Golden Cross)'
                )
                # 使用 95% 的可用资金买入
                cash = self.broker.get_cash()
                size = int((cash * 0.95) / self.data.close[0])
                self.order = self.buy(size=size)
        else:
            # 已持仓，寻找卖出信号（短期均线下穿长期均线）
            if self.crossover < 0:
                self.log(
                    f'SELL SIGNAL, Fast MA: {self.fast_ma[0]:.2f}, '
                    f'Slow MA: {self.slow_ma[0]:.2f} '
                    f'(Death Cross)'
                )
                self.order = self.sell(size=self.position.size)
    
    def stop(self):
        """回测结束时调用"""
        self.log(
            f'(MA Fast {self.params.fast_period}, Slow {self.params.slow_period}) '
            f'Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )

