"""
主入口文件
用于运行交易策略回测
支持命令行参数选择不同的策略
"""

import argparse
import os
from strategies import (
    MACDStrategy, RSIStrategy, MAStrategy,
    BollingerBandsStrategy, DualThrustStrategy,
    MomentumStrategy, TurtleStrategy, AIMACDStrategy,
    AISentimentStrategy
)
from backtest import run_backtest
from strategies.ai_macd import run_ai_macd_backtest


# 策略映射字典
STRATEGIES = {
    'macd': MACDStrategy,
    'rsi': RSIStrategy,
    'ma': MAStrategy,
    'bollinger': BollingerBandsStrategy,
    'dual_thrust': DualThrustStrategy,
    'momentum': MomentumStrategy,
    'turtle': TurtleStrategy,
    'ai_macd': AIMACDStrategy,
    'ai_sentiment': AISentimentStrategy,
}


def get_strategy_class(strategy_name):
    """
    根据策略名称获取策略类
    
    Args:
        strategy_name: 策略名称（macd, rsi, ma）
    
    Returns:
        策略类
    """
    strategy_name = strategy_name.lower()
    if strategy_name not in STRATEGIES:
        available = ', '.join(STRATEGIES.keys())
        raise ValueError(
            f"Unknown strategy: {strategy_name}. "
            f"Available strategies: {available}"
        )
    return STRATEGIES[strategy_name]


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='运行交易策略回测',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 运行 MACD 策略
  python main.py --strategy macd
  
  # 运行 RSI 策略，指定股票代码
  python main.py --strategy rsi --symbol MSFT
  
  # 运行 MA 策略，自定义日期范围
  python main.py --strategy ma --start-date 2021-01-01 --end-date 2023-12-31
  
  # 运行 MACD 策略，自定义初始资金和佣金
  python main.py --strategy macd --initial-cash 50000 --commission 0.002
        """
    )
    
    # 策略选择
    parser.add_argument(
        '--strategy', '-s',
        type=str,
        default='macd',
        choices=list(STRATEGIES.keys()),
        help='选择策略 (默认: macd)'
    )
    
    # 股票代码
    parser.add_argument(
        '--symbol',
        type=str,
        default='AAPL',
        help='股票代码 (默认: AAPL)'
    )
    
    # 日期范围
    parser.add_argument(
        '--start-date',
        type=str,
        default='2020-01-01',
        help='开始日期 YYYY-MM-DD (默认: 2020-01-01)'
    )
    
    parser.add_argument(
        '--end-date',
        type=str,
        default='2024-12-31',
        help='结束日期 YYYY-MM-DD (默认: 2024-12-31)'
    )
    
    # 初始资金
    parser.add_argument(
        '--initial-cash',
        type=float,
        default=10000.0,
        help='初始资金 (默认: 10000.0)'
    )
    
    # 佣金率
    parser.add_argument(
        '--commission',
        type=float,
        default=0.001,
        help='佣金率 (默认: 0.001 = 0.1%%)'
    )
    
    # 是否绘制图表
    parser.add_argument(
        '--no-plot',
        action='store_true',
        help='不绘制图表'
    )
    
    # 解析参数
    args = parser.parse_args()

    # 获取策略类
    try:
        strategy_class = get_strategy_class(args.strategy)
    except ValueError as e:
        print(f"Error: {e}")
        return

    # 如果是AI MACD策略，使用专门的运行函数
    if args.strategy == 'ai_macd':
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            print("\n⚠️  警告: 未设置 OPENAI_API_KEY 环境变量")
            print("   将使用默认MACD参数而非AI优化参数")
            print("\n如何设置API密钥:")
            print("   Windows: set OPENAI_API_KEY=your-api-key-here")
            print("   Linux/Mac: export OPENAI_API_KEY=your-api-key-here\n")

        run_ai_macd_backtest(
            symbol=args.symbol,
            start_date=args.start_date,
            end_date=args.end_date,
            initial_cash=args.initial_cash,
            commission=args.commission,
            api_key=api_key,
            show_plot=not args.no_plot
        )
    else:
        # 运行普通回测
        run_backtest(
            strategy_class=strategy_class,
            symbol=args.symbol,
            start_date=args.start_date,
            end_date=args.end_date,
            initial_cash=args.initial_cash,
            commission=args.commission,
            plot=not args.no_plot
        )


if __name__ == '__main__':
    main()
