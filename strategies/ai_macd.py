"""
AI-Optimized MACD Strategy

AI优化的MACD策略
使用大模型（ChatGPT）基于历史数据自动优化MACD参数
"""

import backtrader as bt
import json
import os
from datetime import datetime, timedelta
import openai


class AIMACDStrategy(bt.Strategy):
    """
    AI-Optimized MACD Strategy:
    - Validates backtest period (max 1 year)
    - Uses LLM to optimize MACD parameters based on 5-year historical data
    - Automatically sets optimal parameters and executes backtest

    AI优化的MACD策略：
    - 验证回测时间不超过1年
    - 使用大模型基于5年历史数据优化MACD参数
    - 自动设置最优参数并执行回测
    """

    params = (
        ('fast_period', 72),      # 快速 EMA 周期（AI优化后设置）
        ('slow_period', 156),     # 慢速 EMA 周期（AI优化后设置）
        ('signal_period', 54),    # 信号线周期（AI优化后设置）
        ('printlog', True),       # 是否打印交易日志
    )

    def __init__(self):
        """Initialize strategy indicators"""
        # MACD indicator
        self.macd = bt.indicators.MACD(
            self.data.close,
            period_me1=self.params.fast_period,
            period_me2=self.params.slow_period,
            period_signal=self.params.signal_period
        )

        # MACD crossover signal
        self.crossover = bt.indicators.CrossOver(self.macd.macd, self.macd.signal)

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

        # Check if we are in the market
        if not self.position:
            # Not in market, look for buy signal
            # Buy when MACD line crosses above signal line
            if self.crossover > 0:
                self.log(
                    f'BUY SIGNAL - MACD: {self.macd.macd[0]:.4f}, '
                    f'Signal: {self.macd.signal[0]:.4f}'
                )
                # Buy with 95% of available cash
                cash = self.broker.get_cash()
                size = int((cash * 0.95) / self.data.close[0])
                self.order = self.buy(size=size)

        else:
            # In market, look for sell signal
            # Sell when MACD line crosses below signal line
            if self.crossover < 0:
                self.log(
                    f'SELL SIGNAL - MACD: {self.macd.macd[0]:.4f}, '
                    f'Signal: {self.macd.signal[0]:.4f}'
                )
                self.order = self.sell(size=self.position.size)

    def stop(self):
        """Called at the end of backtest"""
        self.log(
            f'(AI-MACD Fast={self.params.fast_period}, Slow={self.params.slow_period}, '
            f'Signal={self.params.signal_period}) Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )


def validate_backtest_period(start_date, end_date):
    """
    验证回测时间不能超过1年

    Args:
        start_date: 开始日期（字符串 YYYY-MM-DD）
        end_date: 结束日期（字符串 YYYY-MM-DD）

    Returns:
        bool: 是否有效（不超过1年）

    Raises:
        ValueError: 如果时间范围超过1年
    """
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')

    delta = end - start

    if delta.days > 365:
        raise ValueError(
            f"回测时间范围不能超过1年！当前范围: {delta.days}天 "
            f"({start_date} 到 {end_date})"
        )

    return True


def optimize_macd_with_ai(symbol, start_date=None, end_date=None, api_key=None, model="gpt-4o"):
    """
    使用AI大模型优化MACD参数

    Args:
        symbol: 股票代码
        start_date: 回测开始日期 (YYYY-MM-DD)，用于确定历史数据范围的下限
        end_date: 回测结束日期 (YYYY-MM-DD)，用于确定历史数据范围的终点
        api_key: OpenAI API密钥（如果为None，尝试从环境变量获取）
        model: 使用的模型（默认gpt-4o最新模型）

    Returns:
        dict: 优化后的参数 {'fast_period': int, 'slow_period': int, 'signal_period': int}
    """
    # 设置API密钥
    if api_key is None:
        api_key = os.getenv('OPENAI_API_KEY')

    if not api_key:
        print("警告: 未找到OpenAI API密钥，使用默认参数")
        return {
            'fast_period': 72,
            'slow_period': 156,
            'signal_period': 54
        }

    # 计算历史数据范围：从 end_date 往前730天（2年）到 start_date，用于AI优化参数
    # 注意：4小时数据只能获取最近730天的数据，所以历史数据的结束日期不能早于 end_date - 730天
    from data_provider import DataProvider

    if end_date is None:
        data_end_date = datetime.now()
    else:
        data_end_date = datetime.strptime(end_date, '%Y-%m-%d')
    
    # 4小时数据的最早可用日期：end_date - 730天
    earliest_available_date = data_end_date - timedelta(days=730)
    
    # 历史数据的结束日期是回测的 start_date（用于优化参数）
    if start_date is None:
        # 如果没有提供 start_date，使用 end_date 往前1年作为默认值
        data_end_date_for_ai = data_end_date - timedelta(days=365)
    else:
        data_end_date_for_ai = datetime.strptime(start_date, '%Y-%m-%d')
    
    # 确保历史数据的结束日期不早于最早可用日期
    # 如果 start_date 早于 earliest_available_date，则使用 earliest_available_date 作为结束日期
    if data_end_date_for_ai < earliest_available_date:
        print(f"⚠️  注意: 回测开始日期 {start_date} 早于4小时数据的最早可用日期 {earliest_available_date.strftime('%Y-%m-%d')}")
        print(f"   将使用 {earliest_available_date.strftime('%Y-%m-%d')} 作为历史数据的结束日期")
        data_end_date_for_ai = earliest_available_date
    
    # 历史数据的起始日期：从结束日期往前最多730天，但不早于 earliest_available_date
    # 我们尽量获取1年的历史数据用于AI分析
    data_start_date = data_end_date_for_ai - timedelta(days=365)
    
    # 确保起始日期不早于最早可用日期
    if data_start_date < earliest_available_date:
        data_start_date = earliest_available_date
    
    # 确保历史数据范围有效（起始日期不能晚于结束日期）
    if data_start_date >= data_end_date_for_ai:
        # 如果范围无效，使用 earliest_available_date 到 end_date - 365天
        data_start_date = earliest_available_date
        data_end_date_for_ai = data_end_date - timedelta(days=365)
        if data_end_date_for_ai <= data_start_date:
            # 如果还是无效，使用 earliest_available_date 到 end_date
            data_end_date_for_ai = data_end_date
    
    data_start_str = data_start_date.strftime('%Y-%m-%d')
    data_end_str_for_ai = data_end_date_for_ai.strftime('%Y-%m-%d')
    
    # 计算实际数据范围的天数
    days_diff = (data_end_date_for_ai - data_start_date).days
    
    # 如果历史数据范围太短，给出警告或错误
    if days_diff < 1:
        print(f"❌ 错误: 历史数据范围无效（{days_diff}天）")
        print(f"   原因: 回测开始日期太早，导致无法获取足够的历史数据")
        print(f"   建议: 调整回测开始日期，确保从结束日期往前至少2年有足够的数据")
        print("使用默认参数")
        return {
            'fast_period': 72,
            'slow_period': 156,
            'signal_period': 54
        }
    elif days_diff < 30:
        print(f"⚠️  警告: 历史数据范围较短（{days_diff}天），可能影响AI优化效果")
        print(f"   建议: 确保回测开始日期与结束日期之间至少有30天的间隔")

    print(f"\n正在获取 {symbol} 的历史数据用于AI分析...")
    print(f"历史数据范围（用于优化参数）: {data_start_str} 到 {data_end_str_for_ai} (共 {days_diff} 天)")
    if start_date:
        print(f"回测数据范围: {start_date} 到 {end_date if end_date else 'now'}")
    print(f"说明: 使用回测开始日期之前的历史数据来优化MACD参数")

    dp = DataProvider(interval='4h')
    try:
        print(f"正在从 Yahoo Finance 获取数据...")
        print(f"  股票代码: {symbol}")
        print(f"  开始日期: {data_start_str}")
        print(f"  结束日期: {data_end_str_for_ai}")
        print(f"  时间间隔: 4小时")
        
        historical_data = dp.fetch_data(symbol, data_start_str, data_end_str_for_ai)
        
        # 检查数据是否有效
        if historical_data is None:
            print("❌ 获取历史数据失败: fetch_data 返回 None")
            print("   可能的原因:")
            print("   1. 网络连接问题")
            print("   2. Yahoo Finance API 暂时不可用")
            print("   3. 股票代码不正确")
            print("   4. 日期范围超出可获取范围（4小时数据最多2年）")
            print("使用默认参数")
            return {
                'fast_period': 72,
                'slow_period': 156,
                'signal_period': 54
            }
        
        if historical_data.empty:
            print(f"❌ 获取历史数据失败: 返回的 DataFrame 为空")
            print(f"   日期范围可能没有可用的4小时数据")
            print("使用默认参数")
            return {
                'fast_period': 72,
                'slow_period': 156,
                'signal_period': 54
            }
        
        if len(historical_data) == 0:
            print(f"❌ 获取历史数据失败: 数据长度为 0")
            print("使用默认参数")
            return {
                'fast_period': 72,
                'slow_period': 156,
                'signal_period': 54
            }
        
        print(f"✅ 成功获取 {len(historical_data)} 条历史数据")
        print(f"   数据日期范围: {historical_data.index[0]} 到 {historical_data.index[-1]}")
        print(f"   数据列: {list(historical_data.columns)}")
        
        # 验证数据包含必需的列
        if 'Close' not in historical_data.columns:
            print(f"❌ 获取历史数据失败: 数据缺少 'Close' 列")
            print(f"   可用列: {list(historical_data.columns)}")
            print("   尝试查找其他可能的列名...")
            # 尝试查找不区分大小写的 Close 列
            close_col = None
            for col in historical_data.columns:
                if str(col).lower() == 'close':
                    close_col = col
                    break
            if close_col:
                print(f"   找到列 '{close_col}'，将重命名为 'Close'")
                historical_data = historical_data.rename(columns={close_col: 'Close'})
            else:
                print("使用默认参数")
                return {
                    'fast_period': 72,
                    'slow_period': 156,
                    'signal_period': 54
                }
            
    except Exception as e:
        import traceback
        print(f"❌ 获取历史数据时发生异常: {e}")
        print(f"   异常类型: {type(e).__name__}")
        print("   详细错误信息:")
        traceback.print_exc()
        print("使用默认参数")
        return {
            'fast_period': 72,
            'slow_period': 156,
            'signal_period': 54
        }

    # 准备数据摘要给AI分析
    try:
        # 确保有足够的数据点
        if len(historical_data) < 60:
            print(f"警告: 数据点不足（只有 {len(historical_data)} 个），使用默认参数")
            return {
                'fast_period': 72,
                'slow_period': 156,
                'signal_period': 54
            }
        
        data_summary = {
            'symbol': symbol,
            'period': f'{data_start_str} to {data_end_str_for_ai}',
            'total_bars': len(historical_data),
            'price_stats': {
                'mean': float(historical_data['Close'].mean()),
                'std': float(historical_data['Close'].std()),
                'min': float(historical_data['Close'].min()),
                'max': float(historical_data['Close'].max()),
            },
            'volatility': float(historical_data['Close'].pct_change().std()),
            'recent_trend': 'upward' if historical_data['Close'].iloc[-1] > historical_data['Close'].iloc[-60] else 'downward',
        }
    except Exception as e:
        print(f"处理历史数据时出错: {e}")
        print("使用默认参数")
        return {
            'fast_period': 72,
            'slow_period': 156,
            'signal_period': 54
        }

    # 构建提示词
    prompt = f"""
你是一个专业的量化交易策略优化专家。请基于以下股票的历史数据分析，为MACD策略推荐最优参数。

股票代码: {symbol}
数据周期: {data_summary['period']}
数据点数: {data_summary['total_bars']} (4小时K线)
价格统计:
- 平均价: ${data_summary['price_stats']['mean']:.2f}
- 标准差: ${data_summary['price_stats']['std']:.2f}
- 最低价: ${data_summary['price_stats']['min']:.2f}
- 最高价: ${data_summary['price_stats']['max']:.2f}
- 波动率: {data_summary['volatility']:.4f}
- 近期趋势: {data_summary['recent_trend']}

注意事项:
1. 这是4小时K线数据，1个交易日 = 6个4小时周期
2. 传统日线MACD参数 (12, 26, 9) 对应4小时线应该是 (72, 156, 54)
3. 需要根据该股票的波动率和趋势特征进行调整
4. Fast Period范围: 30-300
5. Slow Period范围: 60-600
6. Signal Period范围: 18-180
7. Fast Period必须小于Slow Period

请分析该股票特征，推荐最优的MACD参数。

直接以JSON格式返回，不要有其他解释文字：
{{
    "fast_period": <整数>,
    "slow_period": <整数>,
    "signal_period": <整数>,
    "reasoning": "<简短说明理由>"
}}
"""

    print("\n正在调用AI大模型分析最优参数...")

    try:
        client = openai.OpenAI(api_key=api_key)

        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个专业的量化交易策略参数优化专家。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )

        # 解析AI响应
        ai_response = response.choices[0].message.content.strip()
        print(f"\nAI响应:\n{ai_response}\n")

        # 尝试提取JSON
        import re
        json_match = re.search(r'\{[\s\S]*\}', ai_response)
        if json_match:
            params = json.loads(json_match.group())

            # 验证参数有效性
            fast = params.get('fast_period', 72)
            slow = params.get('slow_period', 156)
            signal = params.get('signal_period', 54)

            # 参数范围检查
            fast = max(30, min(300, fast))
            slow = max(60, min(600, slow))
            signal = max(18, min(180, signal))

            # 确保fast < slow
            if fast >= slow:
                slow = fast + 30

            optimized_params = {
                'fast_period': int(fast),
                'slow_period': int(slow),
                'signal_period': int(signal)
            }

            print(f"✅ AI优化参数:")
            print(f"   Fast Period: {optimized_params['fast_period']}")
            print(f"   Slow Period: {optimized_params['slow_period']}")
            print(f"   Signal Period: {optimized_params['signal_period']}")
            if 'reasoning' in params:
                print(f"   理由: {params['reasoning']}")

            return optimized_params
        else:
            raise ValueError("无法解析AI返回的JSON")

    except Exception as e:
        print(f"AI优化失败: {e}")
        print("使用默认参数")
        return {
            'fast_period': 72,
            'slow_period': 156,
            'signal_period': 54
        }


def run_ai_macd_backtest(symbol, start_date, end_date, initial_cash=10000.0,
                         commission=0.001, api_key=None, show_plot=True):
    """
    运行AI优化的MACD回测

    Args:
        symbol: 股票代码
        start_date: 回测开始日期 (YYYY-MM-DD)
        end_date: 回测结束日期 (YYYY-MM-DD)
        initial_cash: 初始资金
        commission: 佣金率
        api_key: OpenAI API密钥
        show_plot: 是否显示图表
    """
    print("="*80)
    print("AI优化的MACD策略回测")
    print("="*80)

    # 1. 验证回测时间不超过1年
    print("\n步骤 1: 验证回测时间范围...")
    try:
        validate_backtest_period(start_date, end_date)
        print(f"✅ 时间范围有效: {start_date} 到 {end_date}")
    except ValueError as e:
        print(f"❌ {e}")
        return None

    # 2. 使用AI优化参数
    print("\n步骤 2: 使用AI优化MACD参数...")
    optimal_params = optimize_macd_with_ai(symbol, start_date=start_date, end_date=end_date, api_key=api_key)

    # 3. 运行回测
    print("\n步骤 3: 执行回测...")
    from backtest import run_backtest

    result = run_backtest(
        strategy_class=AIMACDStrategy,
        symbol=symbol,
        start_date=start_date,
        end_date=end_date,
        initial_cash=initial_cash,
        commission=commission,
        plot=show_plot,
        strategy_params=optimal_params
    )

    return result
