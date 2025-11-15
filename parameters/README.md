# 策略参数保存目录

这个目录用于保存各个股票的策略参数配置。

## 文件命名规则

文件名格式：`{股票代码}_{策略名}.json`

### 示例文件名
- `AAPL_MACD_Strategy.json` - 苹果股票的MACD策略参数
- `MSFT_RSI_Strategy.json` - 微软股票的RSI策略参数
- `GOOGL_Turtle_Strategy.json` - 谷歌股票的海龟策略参数
- `TSLA_Bollinger_Bands_Strategy.json` - 特斯拉股票的布林带策略参数

## 文件格式

参数文件使用JSON格式，包含以下字段：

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

### 字段说明

- **symbol**: 股票代码
- **strategy**: 策略名称
- **saved_at**: 保存时间
- **parameters**: 策略参数对象
  - 键：参数名称
  - 值：参数值（可以是整数或浮点数）

## 使用方法

### 在GUI中保存参数

1. 在GUI的左侧面板输入股票代码（如 AAPL）
2. 选择策略（如 MACD Strategy）
3. 在右侧面板调整参数
4. 点击 **"Save Params"** 按钮
5. 参数会自动保存到 `parameters/AAPL_MACD_Strategy.json`

### 在GUI中加载参数

1. 在GUI的左侧面板输入股票代码（如 AAPL）
2. 选择策略（如 MACD Strategy）
3. 点击 **"Load Params"** 按钮
4. 如果存在对应的参数文件，会自动加载
5. 如果不存在，会提示并加载默认值

## 参数文件示例

目录中包含一个示例文件：`EXAMPLE_MACD_Strategy.json`

您可以参考这个示例文件的格式来手动创建或编辑参数文件。

## 注意事项

1. **参数验证**：加载时会自动验证参数是否在允许范围内
2. **策略匹配**：只会加载与当前选择策略匹配的参数文件
3. **自动创建**：目录会在首次保存参数时自动创建
4. **备份建议**：重要的参数配置建议手动备份

## 版本控制

如果使用Git管理项目，建议：
- 将 `.gitkeep` 文件提交到版本控制
- 将实际的参数JSON文件添加到 `.gitignore`（如果参数是个人配置）
- 或者将常用的参数配置提交以便团队共享
