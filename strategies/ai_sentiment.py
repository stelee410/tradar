"""
AI Sentiment-Driven Trading Strategy

AI驱动的市场情绪分析策略
使用大语言模型（GPT-4o）分析市场情绪，结合技术指标进行交易决策
"""

import backtrader as bt
import openai
import os
from datetime import datetime, timedelta
import json


class AISentimentStrategy(bt.Strategy):
    """
    AI Sentiment-Driven Trading Strategy:
    - Uses LLM to analyze market sentiment based on price action and technical indicators
    - Combines AI sentiment analysis with traditional technical signals
    - Makes trading decisions based on AI-generated market insights

    AI情绪驱动的交易策略：
    - 使用大语言模型分析基于价格走势和技术指标的市场情绪
    - 结合AI情绪分析和传统技术信号
    - 基于AI生成的市场洞察做出交易决策
    """

    params = (
        # Technical indicator periods
        ('rsi_period', 14),           # RSI周期 (日线)
        ('sma_fast', 10),             # 快速均线 (日线)
        ('sma_slow', 30),             # 慢速均线 (日线)
        ('volume_period', 20),        # 成交量均线周期 (日线)

        # AI analysis settings
        ('analysis_frequency', 1),    # AI分析频率（每1个bar = 1天分析一次）
        ('confidence_threshold', 0.7), # 置信度阈值（0-1）
        ('use_ai', True),             # 是否使用AI分析

        ('printlog', True),           # 打印交易日志
        ('verbose_log', True),        # 详细日志（命令行显示，GUI中会被过滤）
        ('allow_short', False),       # 是否允许做空
    )

    def __init__(self):
        """Initialize strategy indicators and AI components"""
        # Technical indicators
        self.rsi = bt.indicators.RSI(
            self.data.close,
            period=self.params.rsi_period
        )

        self.sma_fast = bt.indicators.SimpleMovingAverage(
            self.data.close,
            period=self.params.sma_fast
        )

        self.sma_slow = bt.indicators.SimpleMovingAverage(
            self.data.close,
            period=self.params.sma_slow
        )

        self.volume_sma = bt.indicators.SimpleMovingAverage(
            self.data.volume,
            period=self.params.volume_period
        )

        # MACD for additional confirmation
        self.macd = bt.indicators.MACD(
            self.data.close,
            period_me1=12,   # 12天 (日线)
            period_me2=26,   # 26天 (日线)
            period_signal=9  # 9天 (日线)
        )

        # Track orders and AI analysis
        self.order = None
        self.buy_price = None
        self.short_price = None
        self.buy_comm = None

        # AI analysis state
        self.bar_count = 0
        self.last_ai_signal = None
        self.last_ai_confidence = 0.0
        self.last_ai_reasoning = ""

    def notify_order(self, order):
        """Receive order notifications"""
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status in [order.Completed]:
            if order.isbuy():
                # 买入（可能是开多仓或平空仓）
                if not self.position or self.position.size < 0:
                    # 开多仓或平空仓
                    self.buy_price = order.executed.price
                    self.short_price = None
                self.buy_comm = order.executed.comm
                self.log(
                    f'BUY EXECUTED, Price: {order.executed.price:.2f}, '
                    f'Cost: {order.executed.value:.2f}, '
                    f'Comm: {order.executed.comm:.2f}'
                )
            else:  # 卖出（可能是平多仓或开空仓）
                if not self.position or self.position.size > 0:
                    # 平多仓
                    self.buy_price = None
                else:
                    # 开空仓
                    self.short_price = order.executed.price
                    self.buy_price = None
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

    def log(self, txt, dt=None, verbose_only=False):
        """
        Logging function
        
        Args:
            txt: 日志文本
            dt: 日期时间（可选）
            verbose_only: 如果为True，只在verbose_log=True时输出（用于详细调试信息）
        """
        if self.params.printlog:
            # 如果设置了verbose_only，检查verbose_log参数
            if verbose_only and not self.params.verbose_log:
                return
            
            dt = dt or self.datas[0].datetime.date(0)
            print(f'{dt.isoformat()} {txt}')
            # 强制刷新输出，确保实时显示
            import sys
            sys.stdout.flush()

    def get_market_context(self):
        """
        构建市场上下文数据供AI分析

        Returns:
            dict: 包含价格、技术指标等市场数据
        """
        current_date = self.datas[0].datetime.date(0)
        self.log(f"[DATA COLLECTION] Starting market data collection at {current_date}", verbose_only=True)
        
        # Get recent price data (last 30 bars = 30 days in daily timeframe)
        lookback = min(30, len(self.data))
        self.log(f"[DATA COLLECTION] Using lookback period: {lookback} bars (≈{lookback} days)", verbose_only=True)

        recent_closes = [self.data.close[-i] for i in range(lookback-1, -1, -1)]
        recent_highs = [self.data.high[-i] for i in range(lookback-1, -1, -1)]
        recent_lows = [self.data.low[-i] for i in range(lookback-1, -1, -1)]
        recent_volumes = [self.data.volume[-i] for i in range(lookback-1, -1, -1)]
        
        self.log(f"[DATA COLLECTION] Collected {len(recent_closes)} price points", verbose_only=True)

        # Calculate price changes
        price_change_1d = ((self.data.close[0] - self.data.close[-1]) / self.data.close[-1] * 100) if len(self.data) > 1 else 0
        price_change_1w = ((self.data.close[0] - self.data.close[-5]) / self.data.close[-5] * 100) if len(self.data) > 5 else 0

        context = {
            'current_price': float(self.data.close[0]),
            'price_change_1d': float(price_change_1d),
            'price_change_1w': float(price_change_1w),
            'high_52w': float(max(recent_highs)),
            'low_52w': float(min(recent_lows)),

            # Technical indicators
            'rsi': float(self.rsi[0]),
            'sma_fast': float(self.sma_fast[0]),
            'sma_slow': float(self.sma_slow[0]),
            'macd': float(self.macd.macd[0]),
            'macd_signal': float(self.macd.signal[0]),
            'macd_histogram': float(self.macd.macd[0] - self.macd.signal[0]),

            # Volume analysis
            'volume': float(self.data.volume[0]),
            'volume_avg': float(self.volume_sma[0]),
            'volume_ratio': float(self.data.volume[0] / self.volume_sma[0]) if self.volume_sma[0] > 0 else 1.0,

            # Trend information
            'trend': 'upward' if self.sma_fast[0] > self.sma_slow[0] else 'downward',
            'price_vs_sma_fast': float((self.data.close[0] - self.sma_fast[0]) / self.sma_fast[0] * 100),
            'price_vs_sma_slow': float((self.data.close[0] - self.sma_slow[0]) / self.sma_slow[0] * 100),
        }

        self.log(f"[DATA COLLECTION] Market context prepared:", verbose_only=True)
        self.log(f"  - Current Price: ${context['current_price']:.2f}", verbose_only=True)
        self.log(f"  - Price Change (1d): {context['price_change_1d']:+.2f}%", verbose_only=True)
        self.log(f"  - Price Change (1w): {context['price_change_1w']:+.2f}%", verbose_only=True)
        self.log(f"  - RSI: {context['rsi']:.2f}", verbose_only=True)
        self.log(f"  - Trend: {context['trend']}", verbose_only=True)
        self.log(f"  - Volume Ratio: {context['volume_ratio']:.2f}x", verbose_only=True)
        self.log(f"[DATA COLLECTION] Data collection completed", verbose_only=True)

        return context

    def analyze_with_ai(self, context):
        """
        使用AI分析市场情绪和交易信号

        Args:
            context: 市场上下文数据

        Returns:
            dict: {
                'signal': 'buy'/'sell'/'hold',
                'confidence': float (0-1),
                'reasoning': str
            }
        """
        current_date = self.datas[0].datetime.date(0)
        self.log(f"[AI ANALYSIS] Starting AI analysis at {current_date}", verbose_only=True)
        
        # Check if AI is enabled
        if not self.params.use_ai:
            self.log("[AI ANALYSIS] ⚠️  AI analysis is disabled in strategy parameters")
            return {
                'signal': 'hold',
                'confidence': 0.0,
                'reasoning': 'AI analysis disabled'
            }

        # Get API key
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            self.log("[AI ANALYSIS] ❌ ERROR: OPENAI_API_KEY not set, AI analysis disabled")
            return {
                'signal': 'hold',
                'confidence': 0.0,
                'reasoning': 'No API key'
            }
        
        self.log(f"[AI ANALYSIS] ✅ API key found (length: {len(api_key)} chars)", verbose_only=True)

        # Construct prompt for AI
        self.log(f"[AI ANALYSIS] Constructing prompt for AI...", verbose_only=True)
        prompt = f"""
你是一位专业的量化交易分析师。请基于以下市场数据分析当前的交易机会。

市场数据（日线K线）:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
价格信息:
- 当前价格: ${context['current_price']:.2f}
- 1日涨跌: {context['price_change_1d']:+.2f}%
- 1周涨跌: {context['price_change_1w']:+.2f}%
- 周期内高点: ${context['high_52w']:.2f}
- 周期内低点: ${context['low_52w']:.2f}

技术指标:
- RSI (84周期): {context['rsi']:.2f}
- 快速均线 (60周期): ${context['sma_fast']:.2f}
- 慢速均线 (180周期): ${context['sma_slow']:.2f}
- MACD: {context['macd']:.4f}
- MACD信号线: {context['macd_signal']:.4f}
- MACD柱状图: {context['macd_histogram']:.4f}

成交量分析:
- 当前成交量: {context['volume']:.0f}
- 平均成交量: {context['volume_avg']:.0f}
- 成交量比率: {context['volume_ratio']:.2f}x

趋势分析:
- 整体趋势: {context['trend']}
- 价格 vs 快速均线: {context['price_vs_sma_fast']:+.2f}%
- 价格 vs 慢速均线: {context['price_vs_sma_slow']:+.2f}%
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

请分析以上数据，给出交易建议。考虑因素包括：
1. 趋势强度和方向
2. 超买/超卖状态（RSI）
3. 动量变化（MACD）
4. 成交量确认
5. 支撑/阻力位

直接以JSON格式返回，不要有其他文字：
{{
    "signal": "buy/sell/hold",
    "confidence": <0.0-1.0的浮点数>,
    "reasoning": "<简短说明理由，2-3句话>"
}}
"""

        try:
            self.log(f"🤖 Sending request to AI...", verbose_only=True)
            client = openai.OpenAI(api_key=api_key)
            
            import time
            request_start_time = time.time()
            
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位专业的量化交易分析师，擅长技术分析和市场情绪判断。"
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,  # Lower temperature for more consistent analysis
                max_tokens=300
            )
            
            request_duration = time.time() - request_start_time
            self.log(f"✅ AI response received ({request_duration:.1f}s)", verbose_only=True)

            # Parse AI response
            ai_response = response.choices[0].message.content.strip()

            # Extract JSON from response
            import re
            json_match = re.search(r'\{[\s\S]*\}', ai_response)
            if json_match:
                try:
                    result = json.loads(json_match.group())
                except json.JSONDecodeError as e:
                    self.log(f"❌ JSON parsing error: {e}")
                    raise ValueError(f"Failed to parse JSON: {e}")

                # Validate response
                if 'signal' in result and 'confidence' in result and 'reasoning' in result:
                    # Ensure signal is valid
                    if result['signal'] not in ['buy', 'sell', 'hold']:
                        self.log(f"⚠️  Invalid signal '{result['signal']}', using 'hold'")
                        result['signal'] = 'hold'

                    # Ensure confidence is in range
                    result['confidence'] = max(0.0, min(1.0, float(result['confidence'])))

                    # 重要信息：AI决策结果应该始终显示（简化版）
                    self.log(f"🤖 AI Decision: {result['signal'].upper()} (Confidence: {result['confidence']*100:.0f}%)")
                    self.log(f"   Reasoning: {result['reasoning']}")
                    # 强制刷新输出（确保实时显示）
                    import sys
                    sys.stdout.flush()

                    return result
                else:
                    missing_fields = []
                    if 'signal' not in result:
                        missing_fields.append('signal')
                    if 'confidence' not in result:
                        missing_fields.append('confidence')
                    if 'reasoning' not in result:
                        missing_fields.append('reasoning')
                    self.log(f"[AI ANALYSIS] ❌ Invalid response format: missing fields {missing_fields}")
                    raise ValueError(f"Invalid AI response format: missing {missing_fields}")
            else:
                self.log(f"[AI ANALYSIS] ❌ No JSON found in AI response")
                self.log(f"[AI ANALYSIS] Full response: {ai_response}")
                raise ValueError("No JSON found in AI response")

        except Exception as e:
            import traceback
            self.log(f"[AI ANALYSIS] ❌ ERROR: AI analysis failed")
            self.log(f"[AI ANALYSIS] Error type: {type(e).__name__}")
            self.log(f"[AI ANALYSIS] Error message: {str(e)}")
            self.log(f"[AI ANALYSIS] Full traceback:")
            for line in traceback.format_exc().split('\n'):
                if line.strip():
                    self.log(f"[AI ANALYSIS]   {line}")
            return {
                'signal': 'hold',
                'confidence': 0.0,
                'reasoning': f'AI analysis failed: {str(e)}'
            }

    def next(self):
        """Execute strategy logic on each bar"""
        # Check if we have an order pending
        if self.order:
            return

        # Increment bar counter
        self.bar_count += 1
        current_date = self.datas[0].datetime.date(0)
        
            # Perform AI analysis at specified frequency
        if self.bar_count % self.params.analysis_frequency == 0:
            self.log(f"[STRATEGY] Bar #{self.bar_count} - AI analysis trigger (frequency: every {self.params.analysis_frequency} bars)", verbose_only=True)
            self.log(f"[STRATEGY] Current date: {current_date}", verbose_only=True)
            
            context = self.get_market_context()
            ai_analysis = self.analyze_with_ai(context)

            self.last_ai_signal = ai_analysis['signal']
            self.last_ai_confidence = ai_analysis['confidence']
            self.last_ai_reasoning = ai_analysis['reasoning']
            
            self.log(f"[STRATEGY] AI analysis completed and stored:", verbose_only=True)
            self.log(f"  - Signal: {self.last_ai_signal}", verbose_only=True)
            self.log(f"  - Confidence: {self.last_ai_confidence:.2f}", verbose_only=True)
        else:
            # Log that we're skipping AI analysis this bar
            bars_until_next = self.params.analysis_frequency - (self.bar_count % self.params.analysis_frequency)
            if self.bar_count % 10 == 0:  # Only log every 10 bars to avoid spam
                self.log(f"[STRATEGY] Bar #{self.bar_count} - Skipping AI analysis (next in {bars_until_next} bars)", verbose_only=True)

        # Skip if no AI signal yet
        if self.last_ai_signal is None:
            return

        # Check if we are in the market
        if not self.position:
            # Not in market, look for trading signals

            # Buy conditions:
            # 1. AI suggests buy with high confidence
            # 2. Confirm with technical indicators
            if (self.last_ai_signal == 'buy' and
                self.last_ai_confidence >= self.params.confidence_threshold):

                # Additional technical confirmation
                technical_confirm = (
                    self.rsi[0] < 70 and  # Not overbought
                    self.sma_fast[0] > self.sma_slow[0] and  # Uptrend
                    self.data.volume[0] > self.volume_sma[0] * 0.8  # Decent volume
                )

                if technical_confirm:
                    # Buy with 95% of available cash
                    cash = self.broker.get_cash()
                    size = int((cash * 0.95) / self.data.close[0])
                    if size > 0:
                        self.log(f"📈 BUY: {size} shares @ ${self.data.close[0]:.2f}")
                        self.order = self.buy(size=size)

            # Short conditions (if allow_short is enabled):
            # 1. AI suggests sell with high confidence
            # 2. Confirm with technical indicators
            elif (self.last_ai_signal == 'sell' and
                  self.last_ai_confidence >= self.params.confidence_threshold and
                  self.params.allow_short):

                # Additional technical confirmation for short
                technical_confirm_short = (
                    self.rsi[0] > 30 and  # Not oversold
                    self.sma_fast[0] < self.sma_slow[0] and  # Downtrend
                    self.data.volume[0] > self.volume_sma[0] * 0.8  # Decent volume
                )

                if technical_confirm_short:
                    # Short with 95% of available cash
                    cash = self.broker.get_cash()
                    size = int((cash * 0.95) / self.data.close[0])
                    if size > 0:
                        self.log(f"📉 SHORT: {size} shares @ ${self.data.close[0]:.2f}")
                        self.order = self.sell(size=size)

        elif self.position.size > 0:
            # In long position, look for sell signals

            # Sell conditions:
            # 1. AI suggests sell with high confidence
            # OR
            # 2. Stop loss / take profit based on technical indicators

            sell_signal = False
            sell_reason = ""

            # AI-based sell
            if (self.last_ai_signal == 'sell' and
                self.last_ai_confidence >= self.params.confidence_threshold):
                sell_signal = True
                sell_reason = "AI Sell Signal"

            # Technical-based sell (stop loss / take profit)
            elif self.rsi[0] > 80:  # Severe overbought
                sell_signal = True
                sell_reason = "Overbought (RSI > 80)"

            elif self.sma_fast[0] < self.sma_slow[0]:  # Trend reversal
                sell_signal = True
                sell_reason = "Trend Reversal"

            elif self.buy_price and self.data.close[0] < self.buy_price * 0.95:  # 5% stop loss
                sell_signal = True
                sell_reason = "Stop Loss (-5%)"

            if sell_signal:
                self.log(f"📉 SELL: {self.position.size} shares @ ${self.data.close[0]:.2f} ({sell_reason})")
                self.order = self.sell(size=self.position.size)

        elif self.position.size < 0:
            # In short position, look for cover signals

            cover_signal = False
            cover_reason = ""

            # AI-based cover
            if (self.last_ai_signal == 'buy' and
                self.last_ai_confidence >= self.params.confidence_threshold):
                cover_signal = True
                cover_reason = "AI Buy Signal"

            # Technical-based cover
            elif self.rsi[0] < 20:  # Severe oversold
                cover_signal = True
                cover_reason = "Oversold (RSI < 20)"

            elif self.sma_fast[0] > self.sma_slow[0]:  # Trend reversal
                cover_signal = True
                cover_reason = "Trend Reversal"

            elif self.short_price and self.data.close[0] > self.short_price * 1.05:  # 5% stop loss for short
                cover_signal = True
                cover_reason = "Stop Loss (+5%)"

            if cover_signal:
                self.log(f"📈 COVER: {abs(self.position.size)} shares @ ${self.data.close[0]:.2f} ({cover_reason})")
                self.order = self.buy(size=abs(self.position.size))

    def stop(self):
        """Called at the end of backtest"""
        self.log(
            f'(AI Sentiment Strategy) Ending Value: {self.broker.getvalue():.2f}',
            dt=self.datas[0].datetime.date(0)
        )
