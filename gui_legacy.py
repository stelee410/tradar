"""
GUI界面模块
提供图形化界面用于运行交易策略回测
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime, timedelta
import threading
import sys
import io
from contextlib import redirect_stdout, redirect_stderr

from strategies import (
    MACDStrategy, RSIStrategy, MAStrategy,
    BollingerBandsStrategy, DualThrustStrategy,
    MomentumStrategy, TurtleStrategy
)
from backtest import run_backtest


# 策略映射字典
STRATEGIES = {
    'MACD Strategy': MACDStrategy,
    'RSI Strategy': RSIStrategy,
    'MA Strategy': MAStrategy,
    'Bollinger Bands Strategy': BollingerBandsStrategy,
    'Dual Thrust Strategy': DualThrustStrategy,
    'Momentum Strategy': MomentumStrategy,
    'Turtle Strategy': TurtleStrategy,
}


class BacktestGUI:
    """回测GUI应用程序"""

    def __init__(self, root):
        """
        初始化GUI

        Args:
            root: tkinter 根窗口
        """
        self.root = root
        self.root.title("Trading Strategy Backtester")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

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
        main_frame.rowconfigure(2, weight=1)

        # 标题
        title_label = ttk.Label(main_frame,
                               text="Trading Strategy Backtester",
                               style='Title.TLabel')
        title_label.grid(row=0, column=0, pady=(0, 15), sticky=tk.W)

        # 输入区域
        input_frame = self.create_input_section(main_frame)
        input_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # 输出区域
        output_frame = self.create_output_section(main_frame)
        output_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # 按钮区域
        button_frame = self.create_button_section(main_frame)
        button_frame.grid(row=3, column=0, sticky=(tk.W, tk.E))

    def create_input_section(self, parent):
        """
        创建输入区域

        Args:
            parent: 父组件

        Returns:
            ttk.LabelFrame: 输入框架
        """
        frame = ttk.LabelFrame(parent, text="Backtest Parameters", padding="10")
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
            width=30
        )
        strategy_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        row += 1

        # 股票代码
        ttk.Label(frame, text="Symbol:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.symbol_var = tk.StringVar(value='AAPL')
        symbol_entry = ttk.Entry(frame, textvariable=self.symbol_var, width=30)
        symbol_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(frame, text="(e.g., AAPL, MSFT, GOOGL)",
                 foreground='gray').grid(row=row, column=2, sticky=tk.W, padx=(10, 0))
        row += 1

        # 开始日期
        ttk.Label(frame, text="Start Date:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        default_start = (datetime.now() - timedelta(days=365*5)).strftime('%Y-%m-%d')
        self.start_date_var = tk.StringVar(value=default_start)
        start_entry = ttk.Entry(frame, textvariable=self.start_date_var, width=30)
        start_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(frame, text="(YYYY-MM-DD)",
                 foreground='gray').grid(row=row, column=2, sticky=tk.W, padx=(10, 0))
        row += 1

        # 结束日期
        ttk.Label(frame, text="End Date:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        default_end = datetime.now().strftime('%Y-%m-%d')
        self.end_date_var = tk.StringVar(value=default_end)
        end_entry = ttk.Entry(frame, textvariable=self.end_date_var, width=30)
        end_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(frame, text="(YYYY-MM-DD)",
                 foreground='gray').grid(row=row, column=2, sticky=tk.W, padx=(10, 0))
        row += 1

        # 初始资金
        ttk.Label(frame, text="Initial Cash:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.initial_cash_var = tk.StringVar(value='10000.0')
        cash_entry = ttk.Entry(frame, textvariable=self.initial_cash_var, width=30)
        cash_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(frame, text="($)",
                 foreground='gray').grid(row=row, column=2, sticky=tk.W, padx=(10, 0))
        row += 1

        # 佣金率
        ttk.Label(frame, text="Commission:", style='Section.TLabel').grid(
            row=row, column=0, sticky=tk.W, pady=5, padx=(0, 10)
        )
        self.commission_var = tk.StringVar(value='0.001')
        commission_entry = ttk.Entry(frame, textvariable=self.commission_var, width=30)
        commission_entry.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(frame, text="(0.001 = 0.1%)",
                 foreground='gray').grid(row=row, column=2, sticky=tk.W, padx=(10, 0))
        row += 1

        # 是否绘图
        self.plot_var = tk.BooleanVar(value=True)
        plot_check = ttk.Checkbutton(
            frame,
            text="Show Chart",
            variable=self.plot_var
        )
        plot_check.grid(row=row, column=1, sticky=tk.W, pady=5)

        return frame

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
            width=80,
            height=20,
            font=('Courier New', 9),
            bg='#1e1e1e',
            fg='#00ff00',  # 亮绿色
            insertbackground='#00ff00'  # 光标也设为亮绿色
        )
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置文本标签
        self.output_text.tag_configure('success', foreground='#00ff00')  # 亮绿色
        self.output_text.tag_configure('error', foreground='#ff0000')  # 亮红色（错误信息）
        self.output_text.tag_configure('info', foreground='#00ff00')  # 亮绿色
        self.output_text.tag_configure('warning', foreground='#ffff00')  # 黄色（警告信息）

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

        return True, ""

    def clear_output(self):
        """清空输出文本框"""
        self.output_text.delete(1.0, tk.END)
        self.status_var.set("Output cleared")

    def append_output(self, text, tag='info'):
        """
        追加文本到输出框

        Args:
            text: 文本内容
            tag: 文本标签（用于着色，默认为 'info' 显示亮绿色）
        """
        self.output_text.insert(tk.END, text, tag)
        self.output_text.see(tk.END)
        self.output_text.update_idletasks()
    
    def on_closing(self):
        """处理窗口关闭事件"""
        if self.running:
            # 如果回测正在运行，询问用户是否要退出
            if messagebox.askokcancel("Quit", "Backtest is running. Do you want to quit?"):
                self.running = False
                self.root.quit()
                self.root.destroy()
        else:
            # 正常退出
            self.root.quit()
            self.root.destroy()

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
            strategy_class = STRATEGIES[strategy_name]
            symbol = self.symbol_var.get().strip().upper()
            start_date = self.start_date_var.get()
            end_date = self.end_date_var.get()
            initial_cash = float(self.initial_cash_var.get())
            commission = float(self.commission_var.get())
            plot = self.plot_var.get()

            # 捕获标准输出
            output_buffer = io.StringIO()
            error_buffer = io.StringIO()

            with redirect_stdout(output_buffer), redirect_stderr(error_buffer):
                # 运行回测（先不绘图，等显示完信息后再绘图）
                engine, results = run_backtest(
                    strategy_class=strategy_class,
                    symbol=symbol,
                    start_date=start_date,
                    end_date=end_date,
                    initial_cash=initial_cash,
                    commission=commission,
                    plot=False  # 先不绘图，等显示完信息后再绘图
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
                    # 添加成功消息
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
                    
                    # 如果用户选择了显示图表，在显示完信息后再绘图
                    if plot:
                        self.root.after(0, lambda: self.append_output(
                            "\nGenerating charts...\n", 'info'
                        ))
                        # 使用 after 延迟绘图，确保文本先显示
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
    
    def _plot_backtest(self, engine):
        """
        在主线程中绘制回测图表
        （通过 root.after 调用，确保在主线程中执行）
        
        Args:
            engine: BacktestEngine 实例
        """
        try:
            # 在新线程中绘图，避免阻塞 GUI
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


def main():
    """主函数"""
    root = tk.Tk()
    app = BacktestGUI(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        pass
    finally:
        # 确保程序正常退出
        try:
            root.quit()
            root.destroy()
        except:
            pass
        import sys
        sys.exit(0)


if __name__ == '__main__':
    main()
