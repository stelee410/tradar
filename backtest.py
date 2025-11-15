"""
回测引擎模块
负责运行回测和性能分析
"""

import backtrader as bt
from data_provider import fetch_stock_data


class BacktestEngine:
    """回测引擎类"""
    
    def __init__(self, initial_cash=10000.0, commission=0.001, allow_short=False):
        """
        初始化回测引擎
        
        Args:
            initial_cash: 初始资金
            commission: 佣金率（0.001 = 0.1%）
            allow_short: 是否允许做空
        """
        self.initial_cash = initial_cash
        self.commission = commission
        self.allow_short = allow_short
        self.cerebro = None
    
    def setup(self, strategy_class, data, strategy_params=None):
        """
        设置回测环境
        
        Args:
            strategy_class: 策略类
            data: pandas.DataFrame 格式的数据
            strategy_params: 策略参数字典（可选）
        """
        # 创建 Cerebro 引擎
        self.cerebro = bt.Cerebro()
        
        # 添加策略（如果提供了参数，则传递参数）
        if strategy_params:
            self.cerebro.addstrategy(strategy_class, **strategy_params)
        else:
            self.cerebro.addstrategy(strategy_class)
        
        # 转换数据为 backtrader 格式
        data_bt = bt.feeds.PandasData(dataname=data)
        self.cerebro.adddata(data_bt)
        
        # 设置初始资金
        self.cerebro.broker.setcash(self.initial_cash)
        
        # 设置佣金
        self.cerebro.broker.setcommission(commission=self.commission)
        
        # 如果允许做空，设置做空相关参数
        if self.allow_short:
            # 允许做空（不限制做空资金）
            self.cerebro.broker.set_shortcash(False)
            # 允许现金开仓（Cash on Close）
            self.cerebro.broker.set_coc(True)
        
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
        import sys
        sys.stdout.flush()
        
        # 运行回测
        results = self.cerebro.run()
        
        return results
    
    def get_results_summary(self, results):
        """
        获取格式化的回测结果总结字符串
        
        Args:
            results: backtrader 回测结果
        
        Returns:
            str: 格式化的结果字符串
        """
        if not results:
            return "No results available."
        
        strat = results[0]
        lines = []
        
        # 最终投资组合价值
        final_value = self.cerebro.broker.getvalue()
        total_return = final_value - self.initial_cash
        total_return_pct = ((final_value / self.initial_cash - 1) * 100)
        
        lines.append("\n" + "="*80)
        lines.append("TRADING SUMMARY")
        lines.append("="*80)
        lines.append(f"\nInitial Portfolio Value: ${self.initial_cash:,.2f}")
        lines.append(f"Final Portfolio Value: ${final_value:,.2f}")
        lines.append(f"Total Return: ${total_return:,.2f} ({total_return_pct:.2f}%)")
        
        # 性能指标
        lines.append(f"\n{'='*80}")
        lines.append("PERFORMANCE METRICS")
        lines.append(f"{'='*80}")
        
        # Sharpe 比率
        sharpe = strat.analyzers.sharpe.get_analysis()
        sharpe_ratio = sharpe.get('sharperatio', None)
        lines.append(f"Sharpe Ratio: {sharpe_ratio:.4f}" if sharpe_ratio else "Sharpe Ratio: N/A")
        
        # 回撤
        drawdown = strat.analyzers.drawdown.get_analysis()
        lines.append(f"Max Drawdown: {drawdown.max.drawdown:.2f}%")
        lines.append(f"Max Drawdown Period: {drawdown.max.len} days")
        
        # 收益率
        returns = strat.analyzers.returns.get_analysis()
        rtot = returns.get('rtot', 0)
        rnorm100 = returns.get('rnorm100', 0)
        lines.append(f"Total Return: {rtot*100:.2f}%")
        lines.append(f"Average Annual Return: {rnorm100:.2f}%")
        
        # 交易分析
        trades = strat.analyzers.trades.get_analysis()
        
        # 安全地获取交易总数
        try:
            total_trades = trades.get('total', {}).get('closed', 0) if isinstance(trades, dict) else \
                          (trades.total.closed if hasattr(trades, 'total') and hasattr(trades.total, 'closed') else 0)
        except (AttributeError, KeyError, TypeError):
            total_trades = 0
        
        lines.append(f"\n{'='*80}")
        lines.append("TRADE STATISTICS")
        lines.append(f"{'='*80}")
        lines.append(f"\nTotal Trades: {total_trades}")
        
        if total_trades > 0:
            # 安全地获取胜败交易数
            try:
                if isinstance(trades, dict):
                    won = trades.get('won', {}).get('total', 0)
                    lost = trades.get('lost', {}).get('total', 0)
                else:
                    won = trades.won.total if hasattr(trades, 'won') and hasattr(trades.won, 'total') else 0
                    lost = trades.lost.total if hasattr(trades, 'lost') and hasattr(trades.lost, 'total') else 0
            except (AttributeError, KeyError, TypeError):
                won = 0
                lost = 0
            
            win_rate = (won / total_trades * 100) if total_trades > 0 else 0
            
            lines.append(f"Winning Trades: {won}")
            lines.append(f"Losing Trades: {lost}")
            lines.append(f"Win Rate: {win_rate:.2f}%")
            
            # 平均盈亏
            try:
                if isinstance(trades, dict):
                    won_pnl = trades.get('won', {}).get('pnl', {})
                    lost_pnl = trades.get('lost', {}).get('pnl', {})
                    if isinstance(won_pnl, dict) and 'average' in won_pnl:
                        avg_win = won_pnl['average']
                        lines.append(f"Average Win: ${avg_win:.2f}")
                    if isinstance(lost_pnl, dict) and 'average' in lost_pnl:
                        avg_loss = lost_pnl['average']
                        lines.append(f"Average Loss: ${avg_loss:.2f}")
                else:
                    if hasattr(trades, 'won') and hasattr(trades.won, 'pnl') and hasattr(trades.won.pnl, 'average'):
                        avg_win = trades.won.pnl.average
                        lines.append(f"Average Win: ${avg_win:.2f}")
                    if hasattr(trades, 'lost') and hasattr(trades.lost, 'pnl') and hasattr(trades.lost.pnl, 'average'):
                        avg_loss = trades.lost.pnl.average
                        lines.append(f"Average Loss: ${avg_loss:.2f}")
            except (AttributeError, KeyError, TypeError):
                pass
            
            # 最大盈亏
            try:
                if isinstance(trades, dict):
                    won_pnl = trades.get('won', {}).get('pnl', {})
                    lost_pnl = trades.get('lost', {}).get('pnl', {})
                    if isinstance(won_pnl, dict) and 'max' in won_pnl:
                        max_win = won_pnl['max']
                        lines.append(f"Largest Win: ${max_win:.2f}")
                    if isinstance(lost_pnl, dict) and 'max' in lost_pnl:
                        max_loss = lost_pnl['max']
                        lines.append(f"Largest Loss: ${max_loss:.2f}")
                else:
                    if hasattr(trades, 'won') and hasattr(trades.won, 'pnl') and hasattr(trades.won.pnl, 'max'):
                        max_win = trades.won.pnl.max
                        lines.append(f"Largest Win: ${max_win:.2f}")
                    if hasattr(trades, 'lost') and hasattr(trades.lost, 'pnl') and hasattr(trades.lost.pnl, 'max'):
                        max_loss = trades.lost.pnl.max
                        lines.append(f"Largest Loss: ${max_loss:.2f}")
            except (AttributeError, KeyError, TypeError):
                pass
            
            # 盈亏比
            try:
                if isinstance(trades, dict):
                    won_pnl = trades.get('won', {}).get('pnl', {})
                    lost_pnl = trades.get('lost', {}).get('pnl', {})
                    if isinstance(won_pnl, dict) and isinstance(lost_pnl, dict) and \
                       'average' in won_pnl and 'average' in lost_pnl and lost_pnl['average'] != 0:
                        profit_factor = abs(won_pnl['average'] / lost_pnl['average'])
                        lines.append(f"Profit Factor: {profit_factor:.2f}")
                else:
                    if hasattr(trades, 'won') and hasattr(trades.won, 'pnl') and hasattr(trades.won.pnl, 'average') and \
                       hasattr(trades, 'lost') and hasattr(trades.lost, 'pnl') and hasattr(trades.lost.pnl, 'average') and \
                       trades.lost.pnl.average != 0:
                        profit_factor = abs(trades.won.pnl.average / trades.lost.pnl.average)
                        lines.append(f"Profit Factor: {profit_factor:.2f}")
            except (AttributeError, KeyError, TypeError, ZeroDivisionError):
                pass
            
            # 总盈亏
            try:
                if isinstance(trades, dict):
                    won_pnl = trades.get('won', {}).get('pnl', {})
                    lost_pnl = trades.get('lost', {}).get('pnl', {})
                    if isinstance(won_pnl, dict) and 'total' in won_pnl:
                        total_won = won_pnl['total']
                        lines.append(f"Total Profit: ${total_won:.2f}")
                    if isinstance(lost_pnl, dict) and 'total' in lost_pnl:
                        total_lost = lost_pnl['total']
                        lines.append(f"Total Loss: ${total_lost:.2f}")
                else:
                    if hasattr(trades, 'won') and hasattr(trades.won, 'pnl') and hasattr(trades.won.pnl, 'total'):
                        total_won = trades.won.pnl.total
                        lines.append(f"Total Profit: ${total_won:.2f}")
                    if hasattr(trades, 'lost') and hasattr(trades.lost, 'pnl') and hasattr(trades.lost.pnl, 'total'):
                        total_lost = trades.lost.pnl.total
                        lines.append(f"Total Loss: ${total_lost:.2f}")
            except (AttributeError, KeyError, TypeError):
                pass
            
            # 平均持仓时间
            try:
                if isinstance(trades, dict):
                    trade_len = trades.get('len', {})
                    if isinstance(trade_len, dict) and 'average' in trade_len:
                        avg_length = trade_len['average']
                        lines.append(f"Average Trade Length: {avg_length:.1f} days")
                else:
                    if hasattr(trades, 'len') and hasattr(trades.len, 'average'):
                        avg_length = trades.len.average
                        lines.append(f"Average Trade Length: {avg_length:.1f} days")
            except (AttributeError, KeyError, TypeError):
                pass
        
        # 净资产（最终投资组合价值）
        lines.append(f"\n{'='*80}")
        lines.append("NET ASSETS")
        lines.append(f"{'='*80}")
        lines.append(f"\nNet Assets (Final Portfolio Value): ${final_value:,.2f}")
        lines.append(f"\n{'='*80}\n")
        
        return "\n".join(lines)
    
    def print_results(self, results):
        """
        打印回测结果
        
        Args:
            results: backtrader 回测结果
        """
        summary = self.get_results_summary(results)
        print(summary)
    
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
                 initial_cash=10000.0, commission=0.001, plot=True, strategy_params=None, allow_short=False):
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
        strategy_params: 策略参数字典（可选）
    
    Returns:
        tuple: (BacktestEngine, results) 回测引擎实例和结果，失败时返回 (None, None)
    """
    # 打印回测信息
    print(f"\n{'='*80}")
    print(f"Running Backtest")
    print(f"Strategy: {strategy_class.__name__}")
    print(f"Symbol: {symbol}")
    print(f"Period: {start_date} to {end_date}")
    print(f"Initial Capital: ${initial_cash:,.2f}")
    print(f"Commission: {commission*100}%")
    print(f"Allow Short Selling: {allow_short}")
    if strategy_params:
        print(f"Strategy Parameters: {strategy_params}")
    print(f"{'='*80}\n")
    
    # 获取数据
    data = fetch_stock_data(symbol, start_date, end_date)
    if data is None:
        print(f"数据获取失败: {symbol} {start_date} {end_date}")
        return None, None
    else:
        print(f"数据获取成功: {symbol} {start_date} {end_date}")
    
    # 创建并设置回测引擎
    engine = BacktestEngine(initial_cash=initial_cash, commission=commission, allow_short=allow_short)
    engine.setup(strategy_class, data, strategy_params=strategy_params)
    
    # 运行回测
    results = engine.run()
    
    # 打印结果
    engine.print_results(results)
    
    # 绘制图表
    if plot:
        engine.plot()
    
    return engine, results

