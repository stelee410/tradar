# 更新日志

## [2025-01-15] - 参数保存和加载功能

### 新增功能

#### ✨ 策略参数保存和加载
- 添加了 **Save Params** 按钮 - 保存当前策略参数到JSON文件
- 添加了 **Load Params** 按钮 - 从JSON文件加载已保存的参数
- 参数文件按股票代码和策略名称独立保存
- 文件格式：`parameters/{SYMBOL}_{STRATEGY}.json`

#### 📁 参数管理
- 新建 `parameters/` 目录用于存储参数文件
- 自动创建目录结构
- 参数文件包含元数据（股票代码、策略名、保存时间）
- 智能加载：如果没有保存的参数，自动加载默认值

#### 🔒 安全性和验证
- 加载时自动验证策略匹配
- 参数范围检查
- 异常处理和用户友好的错误提示
- JSON格式验证

### 用户界面改进

#### 按钮布局
- 重新设计参数面板底部按钮布局
- 三个按钮并排显示：
  - **Save Params** (保存参数)
  - **Load Params** (加载参数)
  - **Reset to Defaults** (重置默认值)

#### 用户体验
- 保存成功后显示文件名
- 加载时显示保存时间
- 文件不存在时友好提示
- 策略不匹配时自动使用默认值

### 文件结构

```
tradar/
├── parameters/              # 新增：参数保存目录
│   ├── .gitkeep            # 目录占位文件
│   ├── README.md           # 参数目录使用说明
│   └── EXAMPLE_*.json      # 示例参数文件
├── gui.py                  # 更新：添加保存/加载功能
├── GUI_USAGE.md            # 更新：添加参数管理说明
└── README.md               # 更新：添加功能说明
```

### 技术细节

#### 参数文件格式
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

#### 新增方法
- `get_params_filename()` - 生成参数文件路径
- `save_strategy_params()` - 保存参数到JSON
- `load_strategy_params()` - 从JSON加载参数

### 使用示例

#### 保存参数
1. 输入股票代码：AAPL
2. 选择策略：MACD Strategy
3. 调整参数
4. 点击 "Save Params"
5. 保存到：`parameters/AAPL_MACD_Strategy.json`

#### 加载参数
1. 输入股票代码：AAPL
2. 选择策略：MACD Strategy
3. 点击 "Load Params"
4. 自动加载 `parameters/AAPL_MACD_Strategy.json`

### 文档更新
- ✅ README.md - 添加参数保存功能说明
- ✅ GUI_USAGE.md - 详细的参数管理工作流
- ✅ parameters/README.md - 参数目录使用指南
- ✅ CHANGELOG.md - 本更新日志

---

## [2025-01-14] - 高级GUI功能

### 功能
- 动态策略参数调整
- 7种交易策略支持
- 参数验证和范围限制
- 左右分栏布局
- 可滚动参数面板

---

## [2025-01-13] - 基础版本

### 功能
- MACD、RSI、MA策略
- 基础回测功能
- 图表显示
- 命令行界面
