"""
GUI界面模块 V2 - 支持动态策略参数调整
提供图形化界面用于运行交易策略回测，支持自定义策略参数
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime, timedelta
import threading
import sys
import io
import json
import os
from contextlib import redirect_stdout, redirect_stderr

from strategies import (
    MACDStrategy, RSIStrategy, MAStrategy,
    BollingerBandsStrategy, DualThrustStrategy,
    MomentumStrategy, TurtleStrategy, AIMACDStrategy,
    AISentimentStrategy
)
from backtest import run_backtest
from strategies.ai_macd import run_ai_macd_backtest, optimize_macd_with_ai, validate_backtest_period


# 策略映射字典
STRATEGIES = {
    'MACD Strategy': MACDStrategy,
    'RSI Strategy': RSIStrategy,
    'MA Strategy': MAStrategy,
    'Bollinger Bands Strategy': BollingerBandsStrategy,
    'Dual Thrust Strategy': DualThrustStrategy,
    'Momentum Strategy': MomentumStrategy,
    'Turtle Strategy': TurtleStrategy,
    'AI MACD Strategy': AIMACDStrategy,
    'AI Sentiment Strategy': AISentimentStrategy,
}

# 支持做空的策略列表
STRATEGIES_WITH_SHORT = {
    'MACD Strategy',
    'AI Sentiment Strategy',
}

# 策略参数定义（参数名、中文名、默认值、最小值、最大值、描述）
# 注意：所有周期参数已调整为日线K线
STRATEGY_PARAMS = {
    'MACD Strategy': [
        ('fast_period', 'Fast EMA Period', 12, 5, 50, 'Fast EMA period (快速EMA周期 - 日线)'),
        ('slow_period', 'Slow EMA Period', 26, 10, 100, 'Slow EMA period (慢速EMA周期 - 日线)'),
        ('signal_period', 'Signal Period', 9, 3, 30, 'Signal line period (信号线周期 - 日线)'),
    ],
    'RSI Strategy': [
        ('period', 'RSI Period', 14, 5, 50, 'RSI calculation period (RSI计算周期 - 日线)'),
        ('oversold', 'Oversold Threshold', 30, 10, 40, 'Oversold threshold (超卖阈值)'),
        ('overbought', 'Overbought Threshold', 70, 60, 90, 'Overbought threshold (超买阈值)'),
    ],
    'MA Strategy': [
        ('fast_period', 'Fast MA Period', 10, 5, 50, 'Fast moving average period (快速均线周期 - 日线)'),
        ('slow_period', 'Slow MA Period', 30, 10, 200, 'Slow moving average period (慢速均线周期 - 日线)'),
    ],
    'Bollinger Bands Strategy': [
        ('period', 'BB Period', 20, 10, 50, 'Bollinger Bands period (布林带周期 - 日线)'),
        ('devfactor', 'Deviation Factor', 2.0, 1.0, 3.0, 'Standard deviation factor (标准差倍数)'),
    ],
    'Dual Thrust Strategy': [
        ('lookback', 'Lookback Periods', 4, 2, 10, 'Number of days to look back (回看周期 - 日线)'),
        ('k1', 'Upper Coefficient', 0.5, 0.1, 1.0, 'Upper threshold coefficient (上阈值系数)'),
        ('k2', 'Lower Coefficient', 0.5, 0.1, 1.0, 'Lower threshold coefficient (下阈值系数)'),
    ],
    'Momentum Strategy': [
        ('roc_period', 'ROC Period', 12, 5, 30, 'Rate of Change period (ROC周期 - 日线)'),
        ('adx_period', 'ADX Period', 14, 7, 30, 'ADX period (ADX周期 - 日线)'),
        ('adx_threshold', 'ADX Threshold', 25, 15, 40, 'ADX threshold for trend strength (ADX趋势强度阈值)'),
        ('ema_fast', 'Fast EMA', 12, 5, 30, 'Fast EMA period (快速EMA周期 - 日线)'),
        ('ema_slow', 'Slow EMA', 26, 10, 50, 'Slow EMA period (慢速EMA周期 - 日线)'),
        ('volume_factor', 'Volume Factor', 1.2, 1.0, 2.0, 'Volume confirmation factor (成交量确认因子)'),
    ],
    'Turtle Strategy': [
        ('entry_period', 'Entry Period', 20, 10, 50, 'Entry breakout period (入场突破周期 - 日线)'),
        ('exit_period', 'Exit Period', 10, 5, 30, 'Exit breakout period (出场突破周期 - 日线)'),
        ('atr_period', 'ATR Period', 14, 7, 30, 'ATR period (ATR周期 - 日线)'),
        ('risk_percent', 'Risk Percent', 0.02, 0.01, 0.05, 'Risk per trade (每笔交易风险)'),
        ('stop_atr', 'Stop Loss ATR', 2.0, 1.0, 4.0, 'Stop loss in ATR units (止损ATR倍数)'),
    ],
    'AI MACD Strategy': [
        # AI MACD策略不需要用户输入参数，由AI自动优化
    ],
    'AI Sentiment Strategy': [
        ('rsi_period', 'RSI Period', 14, 5, 50, 'RSI周期 (日线)'),
        ('sma_fast', 'Fast SMA', 10, 5, 30, '快速均线周期 (日线)'),
        ('sma_slow', 'Slow SMA', 30, 10, 100, '慢速均线周期 (日线)'),
        ('analysis_frequency', 'AI Analysis Freq', 1, 1, 10, 'AI分析频率（每N个bar）'),
        ('confidence_threshold', 'Confidence Threshold', 0.7, 0.5, 0.95, 'AI置信度阈值'),
        ('use_ai', 'Use AI Analysis', True, None, None, '是否使用AI分析（布尔值）'),
    ],
}


class BacktestGUI:
    """回测GUI应用程序 - 支持动态参数调整"""

    def __init__(self, root):
        """
        初始化GUI

        Args:
            root: tkinter 根窗口
        """
        self.root = root
        self.root.title("Trading Strategy Backtester - Advanced")
        self.root.geometry("1100x750")
        self.root.resizable(True, True)

        # 参数输入框字典
        self.param_widgets = {}
        self.param_frame = None

        # 设置样式
        self.setup_styles()

        # 创建GUI组件
        self.create_widgets()

        # 绑定快捷键
        self.root.bind('<Return>', lambda e: self.run_backtest())
        self.root.bind('<Escape>', lambda e: self.on_closing())

        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # 线程控制
        self.running = False

    def setup_styles(self):
        """设置样式"""
        style = ttk.Style()
        style.theme_use('clam')

        # 配置按钮样式
        style.configure('Run.TButton',
                       font=('Arial', 11, 'bold'),
                       padding=10)

        # 配置标签样式
        style.configure('Title.TLabel',
                       font=('Arial', 14, 'bold'))

        style.configure('Section.TLabel',
                       font=('Arial', 10, 'bold'))

    def create_widgets(self):
        """创建所有GUI组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)

        # 标题
        title_label = ttk.Label(main_frame,
                               text="Trading Strategy Backtester - Advanced",
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 15), sticky=tk.W)

        # 左侧：基本参数
        basic_frame = self.create_basic_params_section(main_frame)
        basic_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N), pady=(0, 10), padx=(0, 5))

        # 右侧：策略参数
        strategy_params_frame = self.create_strategy_params_section(main_frame)
        strategy_params_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N), pady=(0, 10), padx=(5, 0))

        # 输出区域（跨两列）
        output_frame = self.create_output_section(main_frame)
        output_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # 按钮区域（跨两列）
        button_frame = self.create_button_section(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))

    def create_basic_params_section(self, parent):
        """
        创建基本参数区域

        Args:
            parent: 父组件

        Returns:
            ttk.LabelFrame: 基本参数框架
        """
        frame = ttk.LabelFrame(parent, text="Basic Parameters", padding="10")
        frame.columnconfigure(1, weight=1)

        row = 0

        # 策略选择
        ttk.Label(frame, text="Strategy:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.strategy_var = tk.StringVar(value='MACD Strategy')
        strategy_combo = ttk.Combobox(
            frame,
            textvariable=self.strategy_var,
            values=list(STRATEGIES.keys()),
            state='readonly',
            width=25
        )
        strategy_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        # 绑定策略选择变化事件
        strategy_combo.bind('<<ComboboxSelected>>', self.on_strategy_changed)
        # 初始化时也调用一次，设置初始状态
        self.root.after(100, self._on_strategy_changed)
        row += 1

        # 股票代码
        ttk.Label(frame, text="Symbol:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.symbol_var = tk.StringVar(value='AAPL')
        symbol_entry = ttk.Entry(frame, textvariable=self.symbol_var, width=25)
        symbol_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # 开始日期
        ttk.Label(frame, text="Start Date:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        default_start = (datetime.now() - timedelta(days=365*5)).strftime('%Y-%m-%d')
        self.start_date_var = tk.StringVar(value=default_start)
        start_entry = ttk.Entry(frame, textvariable=self.start_date_var, width=25)
        start_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # 结束日期
        ttk.Label(frame, text="End Date:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        default_end = datetime.now().strftime('%Y-%m-%d')
        self.end_date_var = tk.StringVar(value=default_end)
        end_entry = ttk.Entry(frame, textvariable=self.end_date_var, width=25)
        end_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # 初始资金
        ttk.Label(frame, text="Initial Cash:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.initial_cash_var = tk.StringVar(value='10000.0')
        cash_entry = ttk.Entry(frame, textvariable=self.initial_cash_var, width=25)
        cash_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # 佣金率
        ttk.Label(frame, text="Commission:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.commission_var = tk.StringVar(value='0.001')
        commission_entry = ttk.Entry(frame, textvariable=self.commission_var, width=25)
        commission_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # 是否绘图
        self.plot_var = tk.BooleanVar(value=True)
        plot_check = ttk.Checkbutton(
            frame,
            text="Show Chart",
            variable=self.plot_var
        )
        plot_check.grid(row=row, column=1, sticky=tk.W, pady=5)
        row += 1

        # 是否允许做空
        self.allow_short_var = tk.BooleanVar(value=False)
        self.short_check = ttk.Checkbutton(
            frame,
            text="Allow Short Selling",
            variable=self.allow_short_var,
            state='disabled'  # 默认禁用
        )
        self.short_check.grid(row=row, column=1, sticky=tk.W, pady=5)

        return frame

    def create_strategy_params_section(self, parent):
        """
        创建策略参数区域

        Args:
            parent: 父组件

        Returns:
            ttk.LabelFrame: 策略参数框架
        """
        # 外层容器
        container = ttk.LabelFrame(parent, text="Strategy Parameters", padding="10")
        container.columnconfigure(0, weight=1)
        container.rowconfigure(0, weight=1)

        # 创建可滚动框架
        canvas = tk.Canvas(container, height=250, bg='#f0f0f0', highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        self.param_frame = ttk.Frame(canvas)
        
        # 配置 param_frame 的列权重，让输入框列可以扩展
        self.param_frame.columnconfigure(1, weight=1)

        self.param_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        # 创建窗口并绑定宽度更新
        def on_canvas_configure(event):
            canvas_width = event.width
            canvas.itemconfig(canvas_window, width=canvas_width)
        
        canvas_window = canvas.create_window((0, 0), window=self.param_frame, anchor="nw")
        canvas.bind('<Configure>', on_canvas_configure)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # 初始化第一个策略的参数
        self.update_strategy_params()

        return container

    def on_strategy_changed(self, event=None):
        """策略选择改变时的回调"""
        self.update_strategy_params()
        # 更新做空选项的可用状态
        self._on_strategy_changed()
    
    def _on_strategy_changed(self, event=None):
        """当策略选择改变时调用，更新做空选项的可用状态"""
        strategy_name = self.strategy_var.get()
        if strategy_name in STRATEGIES_WITH_SHORT:
            # 策略支持做空，启用做空选项
            self.short_check.config(state='normal')
        else:
            # 策略不支持做空，禁用做空选项并取消勾选
            self.allow_short_var.set(False)
            self.short_check.config(state='disabled')

    def update_strategy_params(self):
        """根据选中的策略更新参数输入框"""
        # 清空现有参数框
        for widget in self.param_frame.winfo_children():
            widget.destroy()
        self.param_widgets.clear()

        # 获取当前选中的策略
        strategy_name = self.strategy_var.get()
        params = STRATEGY_PARAMS.get(strategy_name, [])

        if not params:
            # 特殊处理AI MACD策略
            if strategy_name == 'AI MACD Strategy':
                info_text = "🤖 AI-Optimized Strategy\n\n"
                info_text += "Parameters will be automatically optimized by AI based on 5-year historical data.\n\n"
                info_text += "Requirements:\n"
                info_text += "• Backtest period ≤ 1 year\n"
                info_text += "• OPENAI_API_KEY environment variable set\n\n"
                info_text += "The optimized parameters will be displayed in the output panel."

                ttk.Label(
                    self.param_frame,
                    text=info_text,
                    foreground='#0066cc',
                    justify=tk.LEFT,
                    font=('Arial', 9)
                ).grid(row=0, column=0, columnspan=3, pady=20, padx=10)
            else:
                ttk.Label(
                    self.param_frame,
                    text="No adjustable parameters for this strategy.",
                    foreground='gray'
                ).grid(row=0, column=0, columnspan=3, pady=20)
            return

        # 创建参数输入框
        for idx, (param_name, label, default, min_val, max_val, desc) in enumerate(params):
            row = idx

            # 参数标签
            ttk.Label(
                self.param_frame,
                text=f"{label}:",
                font=('Arial', 9)
            ).grid(row=row, column=0, sticky=tk.W, pady=3, padx=(0, 10))

            # 检查是否是布尔类型参数
            is_boolean = isinstance(default, bool)

            if is_boolean:
                # 布尔参数使用复选框
                var = tk.BooleanVar(value=default)
                checkbox = ttk.Checkbutton(
                    self.param_frame,
                    variable=var
                )
                checkbox.grid(row=row, column=1, sticky=tk.W, pady=3, padx=(0, 5))

                # 描述文字
                ttk.Label(
                    self.param_frame,
                    text="(True/False)",
                    foreground='gray',
                    font=('Arial', 8)
                ).grid(row=row, column=2, sticky=tk.W, pady=3, padx=(5, 0))
            else:
                # 数值参数使用输入框
                var = tk.StringVar(value=str(default))
                entry = ttk.Entry(self.param_frame, textvariable=var)
                entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=3, padx=(0, 5))

                # 参数范围和描述
                range_text = f"[{min_val}-{max_val}]"
                ttk.Label(
                    self.param_frame,
                    text=range_text,
                    foreground='gray',
                    font=('Arial', 8)
                ).grid(row=row, column=2, sticky=tk.W, pady=3, padx=(5, 0))

            # 保存变量
            self.param_widgets[param_name] = {
                'var': var,
                'min': min_val,
                'max': max_val,
                'default': default,
                'is_boolean': is_boolean
            }

        # 添加按钮框架
        button_row = len(params)
        button_frame = ttk.Frame(self.param_frame)
        button_frame.grid(row=button_row, column=0, columnspan=3, pady=10)

        # Save按钮
        save_btn = ttk.Button(
            button_frame,
            text="Save Params",
            command=self.save_strategy_params,
            width=12
        )
        save_btn.grid(row=0, column=0, padx=5)

        # Load按钮
        load_btn = ttk.Button(
            button_frame,
            text="Load Params",
            command=self.load_strategy_params,
            width=12
        )
        load_btn.grid(row=0, column=1, padx=5)

        # Reset按钮
        reset_btn = ttk.Button(
            button_frame,
            text="Reset to Defaults",
            command=self.reset_strategy_params,
            width=16
        )
        reset_btn.grid(row=0, column=2, padx=5)

    def reset_strategy_params(self):
        """重置策略参数为默认值"""
        for param_name, widget_info in self.param_widgets.items():
            if widget_info.get('is_boolean', False):
                # 布尔参数直接设置
                widget_info['var'].set(widget_info['default'])
            else:
                # 数值参数转换为字符串
                widget_info['var'].set(str(widget_info['default']))

    def get_params_filename(self):
        """
        获取参数文件名

        Returns:
            str: 参数文件的完整路径
        """
        symbol = self.symbol_var.get().strip().upper()
        if not symbol:
            symbol = "DEFAULT"

        strategy_name = self.strategy_var.get().replace(' ', '_')
        filename = f"{symbol}_{strategy_name}.json"

        # 确保parameters目录存在
        params_dir = os.path.join(os.path.dirname(__file__), 'parameters')
        os.makedirs(params_dir, exist_ok=True)

        return os.path.join(params_dir, filename)

    def save_strategy_params(self):
        """保存当前策略参数到JSON文件"""
        try:
            # 获取当前参数
            params = self.get_strategy_params()

            # 获取文件路径
            filepath = self.get_params_filename()

            # 保存额外信息
            save_data = {
                'symbol': self.symbol_var.get().strip().upper(),
                'strategy': self.strategy_var.get(),
                'saved_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'parameters': params
            }

            # 写入JSON文件
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)

            messagebox.showinfo(
                "Success",
                f"Parameters saved successfully!\n\nFile: {os.path.basename(filepath)}"
            )

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Failed to save parameters:\n{str(e)}"
            )

    def load_strategy_params(self):
        """从JSON文件加载策略参数"""
        try:
            # 获取文件路径
            filepath = self.get_params_filename()

            # 检查文件是否存在
            if not os.path.exists(filepath):
                # 文件不存在，加载默认值
                messagebox.showinfo(
                    "Info",
                    f"No saved parameters found for:\n{os.path.basename(filepath)}\n\nLoading default values instead."
                )
                self.reset_strategy_params()
                return

            # 读取JSON文件
            with open(filepath, 'r', encoding='utf-8') as f:
                save_data = json.load(f)

            # 验证策略匹配
            if save_data.get('strategy') != self.strategy_var.get():
                messagebox.showwarning(
                    "Warning",
                    f"Parameter file is for '{save_data.get('strategy')}' strategy,\n"
                    f"but current strategy is '{self.strategy_var.get()}'.\n\n"
                    f"Loading default values instead."
                )
                self.reset_strategy_params()
                return

            # 加载参数
            loaded_params = save_data.get('parameters', {})

            # 设置参数值
            for param_name, widget_info in self.param_widgets.items():
                if param_name in loaded_params:
                    widget_info['var'].set(str(loaded_params[param_name]))

            # 显示加载信息
            saved_at = save_data.get('saved_at', 'Unknown')
            messagebox.showinfo(
                "Success",
                f"Parameters loaded successfully!\n\n"
                f"File: {os.path.basename(filepath)}\n"
                f"Saved at: {saved_at}"
            )

        except json.JSONDecodeError:
            messagebox.showerror(
                "Error",
                f"Invalid JSON file:\n{os.path.basename(filepath)}\n\n"
                f"Loading default values instead."
            )
            self.reset_strategy_params()
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Failed to load parameters:\n{str(e)}\n\n"
                f"Loading default values instead."
            )
            self.reset_strategy_params()

    def create_output_section(self, parent):
        """
        创建输出区域

        Args:
            parent: 父组件

        Returns:
            ttk.LabelFrame: 输出框架
        """
        frame = ttk.LabelFrame(parent, text="Backtest Results", padding="10")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        # 滚动文本框
        self.output_text = scrolledtext.ScrolledText(
            frame,
            wrap=tk.WORD,
            width=100,
            height=18,
            font=('Courier New', 9),
            bg='#1e1e1e',
            fg='#00ff00',
            insertbackground='#00ff00'
        )
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置文本标签
        self.output_text.tag_configure('success', foreground='#00ff00')
        self.output_text.tag_configure('error', foreground='#ff0000')
        self.output_text.tag_configure('info', foreground='#00ff00')
        self.output_text.tag_configure('warning', foreground='#ffff00')

        return frame

    def create_button_section(self, parent):
        """
        创建按钮区域

        Args:
            parent: 父组件

        Returns:
            ttk.Frame: 按钮框架
        """
        frame = ttk.Frame(parent)

        # Run按钮
        self.run_button = ttk.Button(
            frame,
            text="Run Backtest",
            command=self.run_backtest,
            style='Run.TButton'
        )
        self.run_button.grid(row=0, column=0, padx=5)

        # Clear按钮
        clear_button = ttk.Button(
            frame,
            text="Clear Output",
            command=self.clear_output
        )
        clear_button.grid(row=0, column=1, padx=5)

        # 状态标签
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(
            frame,
            textvariable=self.status_var,
            foreground='green'
        )
        status_label.grid(row=0, column=2, padx=20)

        return frame

    def validate_inputs(self):
        """
        验证输入参数

        Returns:
            tuple: (is_valid, error_message)
        """
        # 验证股票代码
        symbol = self.symbol_var.get().strip().upper()
        if not symbol:
            return False, "Please enter a stock symbol"

        # 验证日期格式
        try:
            start_date = datetime.strptime(self.start_date_var.get(), '%Y-%m-%d')
            end_date = datetime.strptime(self.end_date_var.get(), '%Y-%m-%d')

            if start_date >= end_date:
                return False, "Start date must be before end date"

            if end_date > datetime.now():
                return False, "End date cannot be in the future"

        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"

        # 验证初始资金
        try:
            initial_cash = float(self.initial_cash_var.get())
            if initial_cash <= 0:
                return False, "Initial cash must be positive"
        except ValueError:
            return False, "Initial cash must be a number"

        # 验证佣金率
        try:
            commission = float(self.commission_var.get())
            if commission < 0 or commission >= 1:
                return False, "Commission must be between 0 and 1"
        except ValueError:
            return False, "Commission must be a number"

        # 验证策略参数
        for param_name, widget_info in self.param_widgets.items():
            # 跳过布尔参数的验证
            if widget_info.get('is_boolean', False):
                continue

            try:
                value = float(widget_info['var'].get())
                min_val = widget_info['min']
                max_val = widget_info['max']

                if value < min_val or value > max_val:
                    return False, f"Parameter '{param_name}' must be between {min_val} and {max_val}"
            except ValueError:
                return False, f"Parameter '{param_name}' must be a number"

        return True, ""

    def get_strategy_params(self):
        """
        获取用户设置的策略参数

        Returns:
            dict: 策略参数字典
        """
        params = {}
        for param_name, widget_info in self.param_widgets.items():
            # 检查是否是布尔参数
            if widget_info.get('is_boolean', False):
                # 布尔参数直接获取值
                value = widget_info['var'].get()
            else:
                # 数值参数需要转换
                value = float(widget_info['var'].get())
                # 如果参数是整数类型（根据默认值判断），转换为整数
                if isinstance(widget_info['default'], int):
                    value = int(value)
            params[param_name] = value
        return params

    def clear_output(self):
        """清空输出文本框"""
        self.output_text.delete(1.0, tk.END)
        self.status_var.set("Output cleared")

    def _filter_gui_output(self, text):
        """
        过滤GUI输出，只保留重要信息
        
        Args:
            text: 原始输出文本
            
        Returns:
            str: 过滤后的文本
        """
        if not text:
            return text
        
        lines = text.split('\n')
        filtered_lines = []
        
        for line in lines:
            # 保留重要的信息
            # 1. 错误和警告
            if any(keyword in line for keyword in ['ERROR', '❌', '⚠️', 'Warning', '错误', '警告']):
                filtered_lines.append(line)
            # 2. 成功信息
            elif any(keyword in line for keyword in ['✅', 'Success', '成功', 'completed', '完成']):
                filtered_lines.append(line)
            # 3. 交易相关（BUY, SELL, EXECUTED等）
            elif any(keyword in line.upper() for keyword in ['BUY', 'SELL', 'EXECUTED', 'ORDER', 'TRADE', 'PROFIT', 'LOSS', 'OPERATION']):
                filtered_lines.append(line)
            # 4. 回测结果摘要
            elif any(keyword in line for keyword in ['TRADING SUMMARY', 'PERFORMANCE METRICS', 'TRADE STATISTICS', 'NET ASSETS', '='*80, 'Running Backtest']):
                filtered_lines.append(line)
            # 5. 策略参数和配置
            elif any(keyword in line for keyword in ['Strategy:', 'Symbol:', 'Period:', 'Initial Capital:', 'Commission:', 'Parameters:', 'Strategy Parameters']):
                filtered_lines.append(line)
            # 6. AI决策（简化版 - 只保留最终决策）
            elif any(keyword in line for keyword in [
                '🤖 AI Decision:',
                '   Reasoning:',
                '🤖 Sending request to AI',
                '✅ AI response received'
            ]):
                filtered_lines.append(line)
            # 7. 过滤掉详细的调试信息（但保留重要状态）
            elif any(keyword in line for keyword in [
                '[DATA COLLECTION]', 
                '[AI ANALYSIS] Starting',  # 会被上面的规则覆盖，但这里更具体
                '[AI ANALYSIS] Constructing', 
                '[AI ANALYSIS] Initializing', 
                '[AI ANALYSIS] Sending request to OpenAI',  # 更具体的匹配
                '[AI ANALYSIS] Parsing', 
                '[AI ANALYSIS] Validating', 
                '[AI ANALYSIS] ✅ Found', 
                '[AI ANALYSIS] ✅ JSON',
                '[AI ANALYSIS] ✅ Received response from OpenAI API (took',  # 更具体的匹配
                '[AI ANALYSIS] Raw AI response', 
                '[AI ANALYSIS] Response preview',
                '[STRATEGY] Bar #', 
                '[STRATEGY] Skipping', 
                '[STRATEGY] Waiting', 
                '[STRATEGY] Current date',
                'Request parameters:', 
                'took', 
                'seconds', 
                'chars'
            ]):
                continue  # 跳过详细日志
            # 8. 保留其他重要行（非空行且不是详细调试信息）
            elif line.strip():
                # 检查是否是日期开头的日志行（可能是交易日志）
                if len(line) > 10 and (line[4] == '-' or line[0].isdigit()):
                    # 检查是否包含重要信息
                    if any(keyword in line.upper() for keyword in ['BUY', 'SELL', 'EXECUTED', 'PROFIT', 'LOSS', 'SIGNAL']):
                        filtered_lines.append(line)
                # 保留其他看起来重要的行（不是详细调试信息）
                elif not any(skip in line for skip in ['[DATA COLLECTION]', '[AI ANALYSIS]', '[STRATEGY]']):
                    filtered_lines.append(line)
        
        # 确保每行都有换行符
        if filtered_lines:
            result = '\n'.join(filtered_lines)
            # 如果结果不为空，确保以换行符结尾
            if result and not result.endswith('\n'):
                result += '\n'
            return result
        return ''
    
    def append_output(self, text, tag='info'):
        """
        追加文本到输出框（GUI中会自动过滤详细日志）

        Args:
            text: 文本内容
            tag: 文本标签（用于着色）
        """
        # 在GUI中过滤输出，只显示重要信息
        filtered_text = self._filter_gui_output(text)
        if filtered_text.strip():  # 只添加非空内容
            # 确保文本以换行符结尾
            if not filtered_text.endswith('\n'):
                filtered_text += '\n'
            self.output_text.insert(tk.END, filtered_text, tag)
            self.output_text.see(tk.END)
            self.output_text.update_idletasks()

    def on_closing(self):
        """处理窗口关闭事件"""
        if self.running:
            if messagebox.askokcancel("Quit", "Backtest is running. Do you want to quit?"):
                self.running = False
                self.root.quit()
                self.root.destroy()
                import sys
                sys.exit(0)
        else:
            self.root.quit()
            self.root.destroy()
            import sys
            sys.exit(0)

    def run_backtest(self):
        """运行回测（在新线程中）"""
        if self.running:
            messagebox.showwarning("Warning", "A backtest is already running!")
            return

        # 验证输入
        is_valid, error_msg = self.validate_inputs()
        if not is_valid:
            messagebox.showerror("Invalid Input", error_msg)
            return

        # 在新线程中运行回测
        thread = threading.Thread(target=self._run_backtest_thread, daemon=True)
        thread.start()

    def _run_backtest_thread(self):
        """在线程中执行回测"""
        self.running = True

        try:
            # 更新UI状态
            self.root.after(0, lambda: self.run_button.config(state='disabled'))
            self.root.after(0, lambda: self.status_var.set("Running..."))
            self.root.after(0, lambda: self.clear_output())

            # 获取参数
            strategy_name = self.strategy_var.get()
            symbol = self.symbol_var.get().strip().upper()
            start_date = self.start_date_var.get()
            end_date = self.end_date_var.get()
            initial_cash = float(self.initial_cash_var.get())
            commission = float(self.commission_var.get())
            plot = self.plot_var.get()
            allow_short = self.allow_short_var.get()

            # 特殊处理AI MACD策略
            if strategy_name == 'AI MACD Strategy':
                self._run_ai_macd_backtest(symbol, start_date, end_date, initial_cash, commission, plot, allow_short)
                return
            
            # 特殊处理AI Sentiment策略（需要实时输出）
            if strategy_name == 'AI Sentiment Strategy':
                self._run_ai_sentiment_backtest(symbol, start_date, end_date, initial_cash, commission, plot, allow_short)
                return

            strategy_class = STRATEGIES[strategy_name]

            # 获取策略参数
            strategy_params = self.get_strategy_params()
            # 添加allow_short参数
            strategy_params['allow_short'] = allow_short

            # 显示策略参数
            params_info = f"\nStrategy Parameters:\n"
            for param_name, value in strategy_params.items():
                params_info += f"  {param_name}: {value}\n"
            self.root.after(0, lambda: self.append_output(params_info, 'info'))

            # 创建带参数的策略类
            # 在GUI中禁用详细日志（verbose_log=False），但保留基本日志（printlog=True）
            class CustomStrategy(strategy_class):
                params = tuple((k, v) for k, v in strategy_params.items()) + (('printlog', True), ('verbose_log', False),)

            # 捕获标准输出
            output_buffer = io.StringIO()
            error_buffer = io.StringIO()

            with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                # 运行回测
                engine, results = run_backtest(
                    strategy_class=CustomStrategy,
                    symbol=symbol,
                    start_date=start_date,
                    end_date=end_date,
                    initial_cash=initial_cash,
                    commission=commission,
                    plot=False,
                    allow_short=allow_short
                )

            # 显示输出
            output = output_buffer.getvalue()
            errors = error_buffer.getvalue()

            if output:
                self.root.after(0, lambda: self.append_output(output, 'info'))

            if errors:
                self.root.after(0, lambda: self.append_output(f"\nErrors:\n{errors}", 'error'))

            # 检查结果并显示交易总结
            if engine is not None and results is not None:
                try:
                    self.root.after(0, lambda: self.append_output(
                        "\n" + "="*80 + "\n", 'success'
                    ))
                    self.root.after(0, lambda: self.append_output(
                        "Backtest completed successfully!\n", 'success'
                    ))
                    self.root.after(0, lambda: self.append_output(
                        "="*80 + "\n", 'success'
                    ))

                    # 获取并显示详细的交易总结
                    summary = engine.get_results_summary(results)
                    self.root.after(0, lambda: self.append_output(summary, 'info'))

                    # 如果用户选择了显示图表
                    if plot:
                        self.root.after(0, lambda: self.append_output(
                            "\nGenerating charts...\n", 'info'
                        ))
                        self.root.after(100, lambda: self._plot_backtest(engine))

                    self.root.after(0, lambda: self.status_var.set("Completed"))
                except Exception as e:
                    import traceback
                    error_msg = f"\nWarning: Could not generate detailed summary\n"
                    error_msg += f"Error: {str(e)}\n"
                    error_msg += f"Traceback:\n{traceback.format_exc()}\n"
                    self.root.after(0, lambda: self.append_output(error_msg, 'warning'))
                    self.root.after(0, lambda: self.status_var.set("Completed with warnings"))
            else:
                self.root.after(0, lambda: self.append_output(
                    "\nBacktest failed. Please check the error messages above.\n",
                    'error'
                ))
                self.root.after(0, lambda: self.status_var.set("Failed"))

        except Exception as e:
            import traceback
            error_msg = f"\n{'='*80}\n"
            error_msg += f"ERROR: {str(e)}\n"
            error_msg += f"{'='*80}\n"
            error_msg += "Traceback:\n"
            error_msg += traceback.format_exc()
            error_msg += f"{'='*80}\n"
            self.root.after(0, lambda: self.append_output(error_msg, 'error'))
            self.root.after(0, lambda: self.status_var.set("Error"))

        finally:
            self.running = False
            self.root.after(0, lambda: self.run_button.config(state='normal'))

    def _run_ai_macd_backtest(self, symbol, start_date, end_date, initial_cash, commission, plot, allow_short=False):
        """运行AI优化的MACD回测"""
        try:
            # 1. 验证时间范围
            self.root.after(0, lambda: self.append_output(
                "\n" + "="*80 + "\n🤖 AI-Optimized MACD Strategy\n" + "="*80 + "\n",
                'info'
            ))

            self.root.after(0, lambda: self.append_output(
                "\nStep 1: Validating backtest period...\n",
                'info'
            ))

            try:
                validate_backtest_period(start_date, end_date)
                self.root.after(0, lambda: self.append_output(
                    f"✅ Time range is valid: {start_date} to {end_date}\n",
                    'success'
                ))
            except ValueError as e:
                self.root.after(0, lambda: self.append_output(
                    f"❌ {str(e)}\n",
                    'error'
                ))
                self.root.after(0, lambda: self.status_var.set("Failed"))
                return

            # 2. 使用AI优化参数
            self.root.after(0, lambda: self.append_output(
                "\nStep 2: Using AI to optimize MACD parameters...\n",
                'info'
            ))

            # 检查环境变量 - 使用多种方法
            api_key = None
            
            # 方法1: os.getenv
            api_key = os.getenv('OPENAI_API_KEY')
            if not api_key:
                # 方法2: os.environ.get
                api_key = os.environ.get('OPENAI_API_KEY')
            if not api_key:
                # 方法3: 直接访问 os.environ
                api_key = os.environ.get('OPENAI_API_KEY', None)
            
            # 调试信息：显示所有环境变量键（包含 OPENAI 的）
            debug_info = "Environment variable check:\n"
            debug_info += f"  os.getenv('OPENAI_API_KEY'): {os.getenv('OPENAI_API_KEY') is not None}\n"
            debug_info += f"  'OPENAI_API_KEY' in os.environ: {'OPENAI_API_KEY' in os.environ}\n"
            openai_vars = [k for k in os.environ.keys() if 'OPENAI' in k.upper()]
            debug_info += f"  Found {len(openai_vars)} environment variable(s) containing 'OPENAI': {openai_vars}\n"
            self.root.after(0, lambda info=debug_info: self.append_output(info, 'info'))
            
            if api_key:
                # 显示环境变量已设置（隐藏实际值，只显示前10个字符）
                masked_key = api_key[:10] + "..." if len(api_key) > 10 else api_key
                self.root.after(0, lambda k=masked_key: self.append_output(
                    f"✅ OPENAI_API_KEY is set: {k}\n",
                    'success'
                ))
            else:
                self.root.after(0, lambda: self.append_output(
                    "⚠️  Warning: OPENAI_API_KEY not set, using default parameters\n",
                    'warning'
                ))
                self.root.after(0, lambda: self.append_output(
                    "💡 Tip: Set OPENAI_API_KEY environment variable to use AI optimization\n",
                    'info'
                ))
                self.root.after(0, lambda: self.append_output(
                    "   You may need to restart your IDE/editor after setting the environment variable.\n",
                    'info'
                ))

            # 捕获AI优化过程的输出
            output_buffer = io.StringIO()
            with redirect_stdout(output_buffer):
                optimal_params = optimize_macd_with_ai(symbol, start_date=start_date, end_date=end_date, api_key=api_key)

            # 显示AI优化过程的输出
            ai_output = output_buffer.getvalue()
            if ai_output:
                self.root.after(0, lambda o=ai_output: self.append_output(o, 'info'))

            # 显示优化后的参数
            params_info = "\n📊 AI-Optimized Parameters:\n"
            params_info += f"  Fast Period: {optimal_params['fast_period']}\n"
            params_info += f"  Slow Period: {optimal_params['slow_period']}\n"
            params_info += f"  Signal Period: {optimal_params['signal_period']}\n\n"
            self.root.after(0, lambda p=params_info: self.append_output(p, 'success'))

            # 3. 运行回测
            self.root.after(0, lambda: self.append_output(
                "Step 3: Running backtest with optimized parameters...\n\n",
                'info'
            ))

            # 捕获回测输出
            output_buffer = io.StringIO()
            error_buffer = io.StringIO()

            with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                engine, results = run_backtest(
                    strategy_class=AIMACDStrategy,
                    symbol=symbol,
                    start_date=start_date,
                    end_date=end_date,
                    initial_cash=initial_cash,
                    commission=commission,
                    plot=False,
                    strategy_params=optimal_params,
                    allow_short=allow_short
                )

            # 显示输出
            output = output_buffer.getvalue()
            errors = error_buffer.getvalue()

            if output:
                self.root.after(0, lambda o=output: self.append_output(o, 'info'))

            if errors:
                self.root.after(0, lambda e=errors: self.append_output(f"\nErrors:\n{e}", 'error'))

            # 检查结果并显示交易总结
            if engine is not None and results is not None:
                try:
                    self.root.after(0, lambda: self.append_output(
                        "\n" + "="*80 + "\n", 'success'
                    ))
                    self.root.after(0, lambda: self.append_output(
                        "✅ AI-Optimized backtest completed successfully!\n", 'success'
                    ))
                    self.root.after(0, lambda: self.append_output(
                        "="*80 + "\n", 'success'
                    ))

                    # 获取并显示详细的交易总结
                    summary = engine.get_results_summary(results)
                    self.root.after(0, lambda s=summary: self.append_output(s, 'info'))

                    # 如果用户选择了显示图表
                    if plot:
                        self.root.after(0, lambda: self.append_output(
                            "\nGenerating charts...\n", 'info'
                        ))
                        self.root.after(100, lambda: self._plot_backtest(engine))

                    self.root.after(0, lambda: self.status_var.set("Completed"))

                except Exception as e:
                    import traceback
                    error_msg = f"\nWarning: Error generating summary:\n{str(e)}\n"
                    error_msg += f"Traceback:\n{traceback.format_exc()}\n"
                    self.root.after(0, lambda m=error_msg: self.append_output(m, 'warning'))
                    self.root.after(0, lambda: self.status_var.set("Completed with warnings"))
            else:
                self.root.after(0, lambda: self.append_output(
                    "\nBacktest failed. Please check the error messages above.\n",
                    'error'
                ))
                self.root.after(0, lambda: self.status_var.set("Failed"))

        except Exception as e:
            import traceback
            error_msg = f"\n{'='*80}\n"
            error_msg += f"ERROR: {str(e)}\n"
            error_msg += f"{'='*80}\n"
            error_msg += "Traceback:\n"
            error_msg += traceback.format_exc()
            error_msg += f"{'='*80}\n"
            self.root.after(0, lambda m=error_msg: self.append_output(m, 'error'))
            self.root.after(0, lambda: self.status_var.set("Error"))

        finally:
            self.running = False
            self.root.after(0, lambda: self.run_button.config(state='normal'))
    
    def _run_ai_sentiment_backtest(self, symbol, start_date, end_date, initial_cash, commission, plot, allow_short=False):
        """运行AI Sentiment策略回测（支持实时输出）"""
        try:
            # 1. 显示开始信息
            self.root.after(0, lambda: self.append_output(
                "\n" + "="*80 + "\n🤖 AI Sentiment Strategy\n" + "="*80 + "\n",
                'info'
            ))
            
            # 获取策略参数
            strategy_params = self.get_strategy_params()
            # 添加allow_short参数
            strategy_params['allow_short'] = allow_short
            
            # 对于AI Sentiment策略，启用verbose_log以显示实时状态
            strategy_params['verbose_log'] = True
            strategy_params['printlog'] = True
            
            # 显示策略参数
            params_info = f"\nStrategy Parameters:\n"
            for param_name, value in strategy_params.items():
                params_info += f"  {param_name}: {value}\n"
            self.root.after(0, lambda: self.append_output(params_info, 'info'))
            
            # 创建带参数的策略类
            class CustomAISentimentStrategy(AISentimentStrategy):
                params = tuple((k, v) for k, v in strategy_params.items())
            
            # 使用实时输出捕获
            import queue
            
            output_queue = queue.Queue()
            error_queue = queue.Queue()
            engine_result = [None]
            results_result = [None]
            
            def capture_output():
                """在线程中运行回测并实时捕获输出"""
                try:
                    # 创建一个自定义的stdout/stderr包装器
                    class RealTimeOutput:
                        def __init__(self, queue_obj, original_stream):
                            self.queue = queue_obj
                            self.original = original_stream
                        
                        def write(self, text):
                            if text.strip():
                                self.queue.put(text)
                            # 同时写入原始流（用于命令行）
                            if self.original:
                                self.original.write(text)
                                self.original.flush()
                        
                        def flush(self):
                            if self.original:
                                self.original.flush()
                    
                    # 保存原始stdout/stderr
                    original_stdout = sys.stdout
                    original_stderr = sys.stderr
                    
                    # 使用自定义输出捕获
                    sys.stdout = RealTimeOutput(output_queue, original_stdout)
                    sys.stderr = RealTimeOutput(error_queue, original_stderr)
                    
                    try:
                        # 运行回测
                        engine, results = run_backtest(
                            strategy_class=CustomAISentimentStrategy,
                            symbol=symbol,
                            start_date=start_date,
                            end_date=end_date,
                            initial_cash=initial_cash,
                            commission=commission,
                            plot=False,
                            strategy_params=strategy_params,
                            allow_short=allow_short
                        )
                        
                        engine_result[0] = engine
                        results_result[0] = results
                        
                    finally:
                        # 恢复原始stdout/stderr
                        sys.stdout = original_stdout
                        sys.stderr = original_stderr
                        # 标记完成
                        output_queue.put(None)  # 结束标记
                        
                except Exception as e:
                    import traceback
                    error_queue.put(f"Error in backtest: {e}\n")
                    error_queue.put(traceback.format_exc())
                    error_queue.put(None)  # 结束标记
            
            # 启动回测线程
            backtest_thread = threading.Thread(target=capture_output, daemon=True)
            backtest_thread.start()
            
            # 实时处理输出
            def process_output():
                """定期检查并显示输出"""
                try:
                    # 处理标准输出
                    while True:
                        try:
                            output = output_queue.get_nowait()
                            if output is None:  # 结束标记
                                break
                            if output:
                                self.root.after(0, lambda o=output: self.append_output(o, 'info'))
                        except queue.Empty:
                            break
                    
                    # 处理错误输出
                    while True:
                        try:
                            error = error_queue.get_nowait()
                            if error is None:  # 结束标记
                                break
                            if error:
                                self.root.after(0, lambda e=error: self.append_output(e, 'error'))
                        except queue.Empty:
                            break
                    
                    # 如果线程还在运行，继续检查
                    if backtest_thread.is_alive():
                        self.root.after(100, process_output)  # 每100ms检查一次
                    else:
                        # 处理剩余输出
                        while True:
                            try:
                                output = output_queue.get_nowait()
                                if output:
                                    self.root.after(0, lambda o=output: self.append_output(o, 'info'))
                            except queue.Empty:
                                break
                        while True:
                            try:
                                error = error_queue.get_nowait()
                                if error:
                                    self.root.after(0, lambda e=error: self.append_output(e, 'error'))
                            except queue.Empty:
                                break
                        
                        # 显示结果摘要
                        if engine_result[0] is not None and results_result[0] is not None:
                            try:
                                summary = engine_result[0].get_results_summary(results_result[0])
                                self.root.after(0, lambda s=summary: self.append_output(s, 'info'))
                            except Exception as e:
                                self.root.after(0, lambda: self.append_output(
                                    f"Warning: Error generating summary: {e}\n", 'warning'
                                ))
                        
                        # 如果用户选择了显示图表
                        if plot and engine_result[0] is not None:
                            self.root.after(0, lambda: self.append_output(
                                "\nGenerating charts...\n", 'info'
                            ))
                            self.root.after(100, lambda: self._plot_backtest(engine_result[0]))
                        
                        self.root.after(0, lambda: self.status_var.set("Completed"))
                        self.running = False
                        self.root.after(0, lambda: self.run_button.config(state='normal'))
                        
                except Exception as e:
                    self.root.after(0, lambda: self.append_output(
                        f"Error processing output: {e}\n", 'error'
                    ))
                    self.running = False
                    self.root.after(0, lambda: self.run_button.config(state='normal'))
            
            # 开始实时处理输出
            self.root.after(100, process_output)
            
        except Exception as e:
            import traceback
            error_msg = f"\n{'='*80}\n"
            error_msg += f"ERROR: {str(e)}\n"
            error_msg += f"{'='*80}\n"
            error_msg += f"Traceback:\n{traceback.format_exc()}\n"
            error_msg += f"{'='*80}\n"
            self.root.after(0, lambda m=error_msg: self.append_output(m, 'error'))
            self.root.after(0, lambda: self.status_var.set("Error"))
            self.running = False
            self.root.after(0, lambda: self.run_button.config(state='normal'))

    def _plot_backtest(self, engine):
        """
        在主线程中绘制回测图表

        Args:
            engine: BacktestEngine 实例
        """
        try:
            def plot_thread():
                try:
                    engine.plot()
                except Exception as e:
                    self.root.after(0, lambda: self.append_output(
                        f"\nWarning: Could not generate chart: {str(e)}\n",
                        'warning'
                    ))

            threading.Thread(target=plot_thread, daemon=True).start()
        except Exception as e:
            self.root.after(0, lambda: self.append_output(
                f"\nWarning: Could not generate chart: {str(e)}\n",
                'warning'
            ))


def _load_env_from_registry():
    """从 Windows 注册表加载环境变量（如果当前进程没有读取到）"""
    if sys.platform != 'win32':
        return
    
    try:
        import winreg
        
        # 如果环境变量已经存在，不需要从注册表读取
        if 'OPENAI_API_KEY' in os.environ:
            return
        
        # 尝试从用户级环境变量读取
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment")
            try:
                value, _ = winreg.QueryValueEx(key, "OPENAI_API_KEY")
                os.environ['OPENAI_API_KEY'] = value
                print(f"[GUI] Loaded OPENAI_API_KEY from User environment")
            except FileNotFoundError:
                pass
            finally:
                winreg.CloseKey(key)
        except Exception:
            pass
        
        # 如果用户级没有，尝试从系统级读取
        if 'OPENAI_API_KEY' not in os.environ:
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")
                try:
                    value, _ = winreg.QueryValueEx(key, "OPENAI_API_KEY")
                    os.environ['OPENAI_API_KEY'] = value
                    print(f"[GUI] Loaded OPENAI_API_KEY from System environment")
                except FileNotFoundError:
                    pass
                finally:
                    winreg.CloseKey(key)
            except PermissionError:
                pass
            except Exception:
                pass
    except ImportError:
        # winreg 不可用（非 Windows 系统）
        pass
    except Exception as e:
        # 忽略所有错误，不影响 GUI 启动
        pass


def main():
    """主函数"""
    import sys
    import os
    
    # 尝试从注册表加载环境变量
    _load_env_from_registry()
    
    root = tk.Tk()
    app = BacktestGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 确保程序正常退出
        try:
            root.quit()
            root.destroy()
        except:
            pass
        
        # 确保所有线程和进程都退出
        try:
            sys.exit(0)
        except:
            # 如果 sys.exit 失败，使用强制退出
            os._exit(0)


if __name__ == '__main__':
    main()
