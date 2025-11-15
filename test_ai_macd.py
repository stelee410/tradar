"""
测试AI优化的MACD策略

使用示例:
1. 设置环境变量: set OPENAI_API_KEY=your-api-key-here
2. 运行测试: python test_ai_macd.py
"""

from strategies.ai_macd import run_ai_macd_backtest
from datetime import datetime, timedelta
import os


def main():
    """主测试函数"""
    print("="*80)
    print("AI优化MACD策略测试")
    print("="*80)

    # 配置参数
    symbol = 'AAPL'  # 股票代码

    # 回测时间范围（不超过1年）
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')

    initial_cash = 10000.0  # 初始资金
    commission = 0.001      # 佣金率

    # 检查是否设置了API密钥
    api_key = os.getenv('OPENAI_API_KEY')

    if not api_key:
        print("\n⚠️  警告: 未设置 OPENAI_API_KEY 环境变量")
        print("   将使用默认MACD参数而非AI优化参数")
        print("\n如何设置API密钥:")
        print("   Windows: set OPENAI_API_KEY=your-api-key-here")
        print("   Linux/Mac: export OPENAI_API_KEY=your-api-key-here")
        print("\n继续使用默认参数进行测试...\n")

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
    print()

    # 运行AI优化的MACD回测
    try:
        result = run_ai_macd_backtest(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            initial_cash=initial_cash,
            commission=commission,
            api_key=api_key,
            show_plot=True
        )

        if result:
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
