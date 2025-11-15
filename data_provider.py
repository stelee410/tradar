"""
数据提供模块
负责从各种数据源获取市场数据
"""

import yfinance as yf
import pandas as pd
import time
import warnings


class DataProvider:
    """数据提供者类，用于从 Yahoo Finance 获取股票数据"""
    
    def __init__(self, max_retries=3, retry_delay=3, interval='4h'):
        """
        初始化数据提供者

        Args:
            max_retries: 最大重试次数
            retry_delay: 重试延迟（秒）
            interval: 数据时间间隔 ('1d', '4h', '1h', etc.)
        """
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.interval = interval
    
    def fetch_data(self, symbol, start_date, end_date):
        """
        从 Yahoo Finance 获取股票数据
        
        Args:
            symbol: 股票代码（如 'AAPL'）
            start_date: 开始日期（YYYY-MM-DD）
            end_date: 结束日期（YYYY-MM-DD）
        
        Returns:
            pandas.DataFrame: 包含 OHLCV 数据的 DataFrame，失败时返回 None
        """
        print(f"Downloading data for {symbol}...")
        data = None
        
        for attempt in range(self.max_retries):
            try:
                # 抑制 yfinance 警告
                warnings.filterwarnings('ignore', category=FutureWarning)
                
                # 使用 Ticker 对象（新版本 yfinance 使用 curl_cffi 内部处理）
                ticker = yf.Ticker(symbol)
                
                # 方法 1a: 使用 period 参数（更可靠）
                try:
                    period = self._calculate_period(start_date, end_date)
                    print(f"Attempt {attempt + 1}: Trying period='{period}' method with interval='{self.interval}'...")
                    data = ticker.history(
                        period=period,
                        interval=self.interval,
                        auto_adjust=True,
                        prepost=False,
                        actions=False
                    )
                    
                    # 如果需要，按日期范围过滤
                    if not data.empty:
                        data.index = pd.to_datetime(data.index)
                        start_dt = pd.to_datetime(start_date)
                        end_dt = pd.to_datetime(end_date)
                        data = data[(data.index >= start_dt) & (data.index <= end_dt)]
                
                except Exception as e1:
                    print(f"  Period method failed: {str(e1)[:100]}")
                    # 方法 1b: 使用 start/end 日期
                    try:
                        print(f"Attempt {attempt + 1}: Trying start/end date method with interval='{self.interval}'...")
                        data = ticker.history(
                            start=start_date,
                            end=end_date,
                            interval=self.interval,
                            auto_adjust=True,
                            prepost=False,
                            actions=False
                        )
                    except Exception as e2:
                        print(f"  Start/end method failed: {str(e2)[:100]}")
                        # 方法 2: 尝试 download 函数
                        try:
                            print(f"Attempt {attempt + 1}: Trying download function with interval='{self.interval}'...")
                            data = yf.download(
                                symbol,
                                start=start_date,
                                end=end_date,
                                interval=self.interval,
                                progress=False,
                                auto_adjust=True,
                                actions=False
                            )
                            
                            # 处理多索引列
                            if isinstance(data.columns, pd.MultiIndex):
                                if symbol in data.columns.levels[1]:
                                    data = data[symbol]
                                else:
                                    data = data.iloc[:, 0]
                        except Exception as e3:
                            print(f"  Download method failed: {str(e3)[:100]}")
                            raise Exception(f"All download methods failed. Last error: {str(e3)}")
                
                # 验证数据
                if data is not None and not data.empty and len(data) > 0:
                    # 确保列名格式正确（首字母大写）
                    data.columns = [
                        col.capitalize() if isinstance(col, str) else col 
                        for col in data.columns
                    ]
                    print(f"Successfully downloaded {len(data)} data points (interval: {self.interval})")
                    print(f"Date range: {data.index[0]} to {data.index[-1]}")
                    return data
                else:
                    raise ValueError(f"Empty data returned for {symbol}")
            
            except Exception as e:
                error_msg = str(e)
                print(f"Attempt {attempt + 1}/{self.max_retries} failed: {error_msg[:200]}")
                
                if attempt < self.max_retries - 1:
                    print(f"Retrying in {self.retry_delay} seconds...")
                    time.sleep(self.retry_delay)
                else:
                    self._print_error_message(symbol, error_msg)
                    return None
        
        return None
    
    def _calculate_period(self, start_date, end_date):
        """
        根据日期范围计算 period 参数
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            str: period 参数值
        """
        start_dt = pd.to_datetime(start_date)
        end_dt = pd.to_datetime(end_date)
        days_diff = (end_dt - start_dt).days
        
        if days_diff <= 5:
            return "5d"
        elif days_diff <= 30:
            return "1mo"
        elif days_diff <= 90:
            return "3mo"
        elif days_diff <= 180:
            return "6mo"
        elif days_diff <= 365:
            return "1y"
        elif days_diff <= 730:
            return "2y"
        elif days_diff <= 1825:
            return "5y"
        else:
            return "max"
    
    def validate_data(self, data):
        """
        验证数据是否包含必需的列
        
        Args:
            data: pandas.DataFrame 数据
        
        Returns:
            bool: 数据是否有效
        """
        if data is None or data.empty:
            print("Error: No data retrieved")
            return False
        
        # 检查必需的列（不区分大小写）
        required_columns_lower = ['open', 'high', 'low', 'close', 'volume']
        data_columns_lower = [
            col.lower() if isinstance(col, str) else str(col).lower() 
            for col in data.columns
        ]
        
        missing_cols = [
            col for col in required_columns_lower 
            if col not in data_columns_lower
        ]
        
        if missing_cols:
            print(f"Error: Data missing required columns: {missing_cols}")
            print(f"Available columns: {list(data.columns)}")
            return False
        
        return True
    
    def _print_error_message(self, symbol, error_msg):
        """打印错误信息和故障排除提示"""
        print(f"\n{'='*80}")
        print(f"Error: Failed to download data for {symbol} after {self.max_retries} attempts")
        print(f"Last error: {error_msg[:300]}")
        print(f"{'='*80}")
        print("\nTroubleshooting tips:")
        print("1. Check your internet connection and firewall settings")
        print("2. Verify the symbol is correct (e.g., 'AAPL' for Apple)")
        print("3. Try updating yfinance: pip install --upgrade yfinance")
        print("4. Yahoo Finance API may be temporarily unavailable or blocking requests")
        print("5. Try running the script again later")
        print("6. Consider using a VPN if you're in a restricted region")


def fetch_stock_data(symbol, start_date, end_date):
    """
    便捷函数：获取股票数据
    
    Args:
        symbol: 股票代码
        start_date: 开始日期（YYYY-MM-DD）
        end_date: 结束日期（YYYY-MM-DD）
    
    Returns:
        pandas.DataFrame: 股票数据，失败时返回 None
    """
    provider = DataProvider()
    data = provider.fetch_data(symbol, start_date, end_date)
    
    if data is not None and provider.validate_data(data):
        return data
    
    return None

