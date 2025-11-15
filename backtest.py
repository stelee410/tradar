"""
回测引擎模块
负责运行回测和性能分析
"""

import backtrader as bt
from data_provider import fetch_stock_data


class BacktestEngine:
    """回测引擎类"""
    
    def __init__(self, initial_cash=10000.0, commission=0.001):
        """
        初始化回测引擎
        
        Args:
            initial_cash: 初始资金
            commission: 佣金率（0.001 = 0.1%）
        """
        self.initial_cash = initial_cash
        self.commission = commission
        self.cerebro = None
    
    def setup(self, strategy_class, data):
        """
        设置回测环境
        
        Args:
            strategy_class: 策略类
            data: pandas.DataFrame 格式的数据
        """
        # 创建 Cerebro 引擎
        self.cerebro = bt.Cerebro()
        
        # 添加策略
        self.cerebro.addstrategy(strategy_class)
        
        # 转换数据为 backtrader 格式
        data_bt = bt.feeds.PandasData(dataname=data)
        self.cerebro.adddata(data_bt)
        
        # 设置初始资金
        self.cerebro.broker.setcash(self.initial_cash)
        
        # 设置佣金
        self.cerebro.broker.setcommission(commission=self.commission)
        
        # 添加分析器
        self.cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
        self.cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
        self.cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
        self.cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
    
    def run(self):
        """
        运行回测
        
        Returns:
            backtrader 策略结果
        """
        if self.cerebro is None:
            raise ValueError("Backtest engine not setup. Call setup() first.")
        
        # 打印初始投资组合价值
        print(f'\nStarting Portfolio Value: ${self.cerebro.broker.getvalue():,.2f}')
        
        # 运行回测
        results = self.cerebro.run()
        
        return results
    
    def print_results(self, results):
        """
        打印回测结果
        
        Args:
            results: backtrader 回测结果
        """
        if not results:
            return
        
        strat = results[0]
        
        # 打印最终投资组合价值
        final_value = self.cerebro.broker.getvalue()
        print(f'\nFinal Portfolio Value: ${final_value:,.2f}')
        print(
            f'Total Return: ${final_value - self.initial_cash:,.2f} '
            f'({((final_value/self.initial_cash - 1) * 100):.2f}%)'
        )
        
        # 打印性能指标
        print(f"\n{'='*80}")
        print("PERFORMANCE METRICS")
        print(f"{'='*80}")
        
        # Sharpe 比率
        sharpe = strat.analyzers.sharpe.get_analysis()
        print(f"Sharpe Ratio: {sharpe.get('sharperatio', 'N/A')}")
        
        # 回撤
        drawdown = strat.analyzers.drawdown.get_analysis()
        print(f"Max Drawdown: {drawdown.max.drawdown:.2f}%")
        print(f"Max Drawdown Period: {drawdown.max.len} days")
        
        # 收益率
        returns = strat.analyzers.returns.get_analysis()
        rtot = returns.get('rtot', 0)
        rnorm100 = returns.get('rnorm100', 0)
        print(f"Total Return: {rtot*100:.2f}%")
        print(f"Average Annual Return: {rnorm100:.2f}%")
        
        # 交易分析
        trades = strat.analyzers.trades.get_analysis()
        total_trades = trades.total.closed if hasattr(trades, 'total') else 0
        print(f"\nTotal Trades: {total_trades}")
        
        if total_trades > 0:
            won = trades.won.total if hasattr(trades.won, 'total') else 0
            lost = trades.lost.total if hasattr(trades.lost, 'total') else 0
            win_rate = (won / total_trades * 100) if total_trades > 0 else 0
            print(f"Winning Trades: {won}")
            print(f"Losing Trades: {lost}")
            print(f"Win Rate: {win_rate:.2f}%")
            
            if hasattr(trades.won, 'pnl'):
                print(f"Average Win: ${trades.won.pnl.average:.2f}")
            if hasattr(trades.lost, 'pnl'):
                print(f"Average Loss: ${trades.lost.pnl.average:.2f}")
        
        print(f"{'='*80}\n")
    
    def plot(self, style='candlestick', barup='green', bardown='red', volume=False):
        """
        绘制回测结果图表
        
        Args:
            style: 图表样式
            barup: 上涨柱颜色
            bardown: 下跌柱颜色
            volume: 是否显示成交量
        """
        if self.cerebro is None:
            raise ValueError("Backtest engine not setup. Call setup() first.")
        
        print("Generating charts...")
        self.cerebro.plot(
            style=style, 
            barup=barup, 
            bardown=bardown,
            volume=volume, 
            iplot=False
        )


def run_backtest(strategy_class, symbol, start_date, end_date,
                 initial_cash=10000.0, commission=0.001, plot=True):
    """
    便捷函数：运行完整的回测流程
    
    Args:
        strategy_class: 策略类
        symbol: 股票代码
        start_date: 开始日期（YYYY-MM-DD）
        end_date: 结束日期（YYYY-MM-DD）
        initial_cash: 初始资金
        commission: 佣金率
        plot: 是否绘制图表
    
    Returns:
        BacktestEngine: 回测引擎实例，失败时返回 None
    """
    # 打印回测信息
    print(f"\n{'='*80}")
    print(f"Running Backtest")
    print(f"Strategy: {strategy_class.__name__}")
    print(f"Symbol: {symbol}")
    print(f"Period: {start_date} to {end_date}")
    print(f"Initial Capital: ${initial_cash:,.2f}")
    print(f"Commission: {commission*100}%")
    print(f"{'='*80}\n")
    
    # 获取数据
    data = fetch_stock_data(symbol, start_date, end_date)
    if data is None:
        return None
    
    # 创建并设置回测引擎
    engine = BacktestEngine(initial_cash=initial_cash, commission=commission)
    engine.setup(strategy_class, data)
    
    # 运行回测
    results = engine.run()
    
    # 打印结果
    engine.print_results(results)
    
    # 绘制图表
    if plot:
        engine.plot()
    
    return engine

