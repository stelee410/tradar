# GUI使用指南 - 高级参数调整版

## 启动方式

### 推荐：使用高级GUI（支持参数调整）
```bash
python gui.py
```

### 备选：使用基础GUI（不支持参数调整）
```bash
python gui_legacy.py
```

## 高级GUI功能特性

### 1. 基本参数设置（左侧面板）

- **Strategy（策略选择）**
  - 下拉菜单选择7种策略之一
  - 选择不同策略时，右侧参数面板会自动更新

- **Symbol（股票代码）**
  - 输入美股代码，如 AAPL, MSFT, GOOGL, TSLA
  - 支持所有Yahoo Finance支持的股票

- **Start Date / End Date（日期范围）**
  - 格式：YYYY-MM-DD
  - 例如：2020-01-01 到 2024-12-31

- **Initial Cash（初始资金）**
  - 默认：10000 美元
  - 可自定义任意金额

- **Commission（佣金率）**
  - 默认：0.001 (即 0.1%)
  - 范围：0 到 1 之间

- **Show Chart（显示图表）**
  - 勾选：回测完成后显示可视化图表
  - 不勾选：仅显示文本结果

### 2. 策略参数设置（右侧面板）

每个策略都有可调整的参数，选择不同策略时会自动显示对应参数：

#### 参数管理按钮

- **Save Params（保存参数）**
  - 将当前参数保存到JSON文件
  - 文件名格式：`{股票代码}_{策略名}.json`
  - 例如：`AAPL_MACD_Strategy.json`
  - 保存位置：`parameters/` 目录

- **Load Params（加载参数）**
  - 根据当前股票代码和策略加载已保存的参数
  - 如果没有保存的参数文件，自动加载默认值
  - 会显示参数的保存时间

- **Reset to Defaults（重置为默认值）**
  - 将所有参数重置为策略的默认值
  - 不会影响已保存的参数文件

#### MACD Strategy 参数
- **Fast EMA Period** (快速EMA周期)
  - 默认：12
  - 范围：5-50
  - 说明：快速移动平均线的周期

- **Slow EMA Period** (慢速EMA周期)
  - 默认：26
  - 范围：10-100
  - 说明：慢速移动平均线的周期

- **Signal Period** (信号线周期)
  - 默认：9
  - 范围：3-30
  - 说明：信号线的平滑周期

#### RSI Strategy 参数
- **RSI Period** (RSI周期)
  - 默认：14
  - 范围：5-50

- **Oversold Threshold** (超卖阈值)
  - 默认：30
  - 范围：10-40
  - 低于此值认为超卖，产生买入信号

- **Overbought Threshold** (超买阈值)
  - 默认：70
  - 范围：60-90
  - 高于此值认为超买，产生卖出信号

#### MA Strategy 参数
- **Fast MA Period** (快速均线周期)
  - 默认：10
  - 范围：5-50

- **Slow MA Period** (慢速均线周期)
  - 默认：30
  - 范围：20-200

#### Bollinger Bands Strategy 参数
- **BB Period** (布林带周期)
  - 默认：20
  - 范围：10-50

- **Deviation Factor** (标准差倍数)
  - 默认：2.0
  - 范围：1.0-3.0
  - 布林带上下轨的宽度

#### Dual Thrust Strategy 参数
- **Lookback Days** (回看天数)
  - 默认：4
  - 范围：2-10

- **Upper Coefficient** (上阈值系数)
  - 默认：0.5
  - 范围：0.1-1.0

- **Lower Coefficient** (下阈值系数)
  - 默认：0.5
  - 范围：0.1-1.0

#### Momentum Strategy 参数
- **ROC Period** (ROC周期)
  - 默认：12
  - 范围：5-30

- **ADX Period** (ADX周期)
  - 默认：14
  - 范围：7-30

- **ADX Threshold** (ADX阈值)
  - 默认：25
  - 范围：15-40

- **Fast EMA** (快速EMA)
  - 默认：12
  - 范围：5-30

- **Slow EMA** (慢速EMA)
  - 默认：26
  - 范围：15-50

- **Volume Factor** (成交量因子)
  - 默认：1.2
  - 范围：1.0-2.0

#### Turtle Strategy 参数
- **Entry Period** (入场周期)
  - 默认：20
  - 范围：10-50

- **Exit Period** (出场周期)
  - 默认：10
  - 范围：5-30

- **ATR Period** (ATR周期)
  - 默认：14
  - 范围：7-30

- **Risk Percent** (风险百分比)
  - 默认：0.02 (2%)
  - 范围：0.01-0.05

- **Stop Loss ATR** (止损ATR倍数)
  - 默认：2.0
  - 范围：1.0-4.0

### 3. 运行回测

1. 设置好所有参数后，点击 **"Run Backtest"** 按钮
2. 等待数据下载和回测完成
3. 在输出区域查看详细结果

### 4. 输出结果

输出区域会显示：
- 策略参数配置信息
- 每笔交易的详细记录
- 性能指标：
  - 初始/最终投资组合价值
  - 总回报和回报率
  - Sharpe比率
  - 最大回撤
  - 年化收益率
  - 交易统计（胜率、平均盈亏等）
  - 净资产

### 5. 快捷键

- **Enter** - 运行回测
- **Escape** - 退出程序

### 6. 其他功能

- **Clear Output** - 清空输出区域
- **状态指示器** - 显示当前运行状态（Ready / Running / Completed / Failed）

## 参数保存和加载工作流

### 工作流示例

#### 场景1：为AAPL保存MACD参数
```
1. Symbol输入框：输入 AAPL
2. Strategy选择：MACD Strategy
3. 调整参数：
   - Fast EMA Period: 8
   - Slow EMA Period: 21
   - Signal Period: 5
4. 点击 "Save Params" 按钮
5. 文件保存为：parameters/AAPL_MACD_Strategy.json
```

#### 场景2：加载已保存的参数
```
1. Symbol输入框：输入 AAPL
2. Strategy选择：MACD Strategy
3. 点击 "Load Params" 按钮
4. 自动从 parameters/AAPL_MACD_Strategy.json 加载参数
5. 参数输入框自动填充已保存的值
```

#### 场景3：切换股票代码
```
1. 当前：AAPL + MACD Strategy (已有保存的参数)
2. 切换到：MSFT
3. 点击 "Load Params"
4. 如果存在 MSFT_MACD_Strategy.json，加载该文件
5. 如果不存在，加载默认值并提示用户
```

### 参数文件格式

参数文件以JSON格式保存在 `parameters/` 目录：

```json
{
  "symbol": "AAPL",
  "strategy": "MACD Strategy",
  "saved_at": "2025-01-15 14:30:00",
  "parameters": {
    "fast_period": 8,
    "slow_period": 21,
    "signal_period": 5
  }
}
```

### 参数文件命名规则

- 格式：`{SYMBOL}_{STRATEGY_NAME}.json`
- 示例：
  - `AAPL_MACD_Strategy.json`
  - `MSFT_RSI_Strategy.json`
  - `GOOGL_Turtle_Strategy.json`
  - `TSLA_Bollinger_Bands_Strategy.json`

## 使用示例

### 示例1：测试激进的MACD策略
```
Strategy: MACD Strategy
Fast EMA Period: 8 (更快速)
Slow EMA Period: 20 (更敏感)
Signal Period: 5 (更快反应)
```

### 示例2：保守的RSI策略
```
Strategy: RSI Strategy
RSI Period: 21 (更平滑)
Oversold: 25 (更早买入)
Overbought: 75 (更晚卖出)
```

### 示例3：长期趋势MA策略
```
Strategy: MA Strategy
Fast MA Period: 50
Slow MA Period: 200 (经典的50/200日均线交叉)
```

## 参数调优建议

1. **从默认参数开始**
   - 先运行默认参数，观察表现
   - 然后逐步调整单个参数

2. **避免过度优化**
   - 不要为了历史数据完美表现而过度调参
   - 注意参数的实际意义和市场逻辑

3. **测试多个时间段**
   - 在不同市场环境下测试策略
   - 验证参数的稳健性

4. **记录参数组合**
   - 记录表现好的参数组合
   - 分析参数对结果的影响

## 注意事项

1. **参数验证**
   - 所有参数必须在允许范围内
   - 参数类型必须正确（整数/小数）

2. **策略切换**
   - 切换策略后参数面板会自动更新
   - 注意查看新策略的参数说明

3. **回测运行中**
   - 回测运行时无法再次启动
   - 可以关闭窗口停止回测

4. **图表显示**
   - 图表在新窗口中显示
   - 关闭图表窗口继续使用GUI
