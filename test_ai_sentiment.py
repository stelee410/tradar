"""
测试AI情绪分析策略

使用示例:
1. 设置环境变量: set OPENAI_API_KEY=your-api-key-here
2. 运行测试: python test_ai_sentiment.py
"""

from strategies.ai_sentiment import AISentimentStrategy
from backtest import run_backtest
from datetime import datetime, timedelta
import os


def main():
    """主测试函数"""
    print("="*80)
    print("AI情绪分析策略测试")
    print("="*80)

    # 配置参数
    symbol = 'AAPL'  # 股票代码

    # 回测时间范围（建议不超过3个月，因为AI分析会较慢）
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')

    initial_cash = 10000.0  # 初始资金
    commission = 0.001      # 佣金率

    # 检查是否设置了API密钥
    api_key = os.getenv('OPENAI_API_KEY')

    if not api_key:
        print("\n⚠️  警告: 未设置 OPENAI_API_KEY 环境变量")
        print("   AI分析将被禁用，策略将仅使用技术指标")
        print("\n如何设置API密钥:")
        print("   Windows: set OPENAI_API_KEY=your-api-key-here")
        print("   Linux/Mac: export OPENAI_API_KEY=your-api-key-here")
        print("\n继续使用技术指标进行测试...\n")

        response = input("是否继续? (y/n): ")
        if response.lower() != 'y':
            print("测试取消")
            return
    else:
        print(f"✅ 已检测到 OPENAI_API_KEY: {api_key[:8]}...")

    print(f"\n回测配置:")
    print(f"  股票代码: {symbol}")
    print(f"  开始日期: {start_date}")
    print(f"  结束日期: {end_date}")
    print(f"  初始资金: ${initial_cash:,.2f}")
    print(f"  佣金率: {commission*100}%")
    print(f"  AI分析: {'启用' if api_key else '禁用'}")
    print()

    # 策略参数
    strategy_params = {
        'rsi_period': 84,
        'sma_fast': 60,
        'sma_slow': 180,
        'analysis_frequency': 6,  # 每6个bar（1天）分析一次
        'confidence_threshold': 0.7,
        'use_ai': True if api_key else False,
        'printlog': True
    }

    print("策略参数:")
    for key, value in strategy_params.items():
        print(f"  {key}: {value}")
    print()

    # 运行回测
    try:
        print("开始回测...")
        print("="*80)

        engine, results = run_backtest(
            strategy_class=AISentimentStrategy,
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            initial_cash=initial_cash,
            commission=commission,
            plot=True,
            strategy_params=strategy_params
        )

        if engine and results:
            print("\n" + "="*80)
            print("✅ 回测完成！")
            print("="*80)
        else:
            print("\n❌ 回测失败")

    except Exception as e:
        print(f"\n❌ 测试过程中出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
