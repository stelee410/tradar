# GUI布尔参数支持更新

## 🐛 问题描述

GUI在处理AI Sentiment Strategy的 `use_ai` 布尔参数时，显示错误提示："use_ai Must be a number"

## ✅ 修复内容

### 1. 参数界面渲染 (`update_strategy_params`)

**修改前**：所有参数都使用文本输入框
```python
var = tk.StringVar(value=str(default))
entry = ttk.Entry(self.param_frame, textvariable=var)
```

**修改后**：布尔参数使用复选框
```python
if is_boolean:
    var = tk.BooleanVar(value=default)
    checkbox = ttk.Checkbutton(self.param_frame, variable=var)
else:
    var = tk.StringVar(value=str(default))
    entry = ttk.Entry(self.param_frame, textvariable=var)
```

### 2. 参数获取 (`get_strategy_params`)

**修改前**：强制转换所有参数为浮点数
```python
value = float(widget_info['var'].get())
```

**修改后**：根据类型分别处理
```python
if widget_info.get('is_boolean', False):
    value = widget_info['var'].get()  # 直接获取布尔值
else:
    value = float(widget_info['var'].get())  # 转换数值
```

### 3. 参数验证 (`validate_inputs`)

**修改前**：验证所有参数为数值
```python
for param_name, widget_info in self.param_widgets.items():
    value = float(widget_info['var'].get())  # 布尔参数会报错
```

**修改后**：跳过布尔参数验证
```python
for param_name, widget_info in self.param_widgets.items():
    if widget_info.get('is_boolean', False):
        continue  # 跳过布尔参数
    value = float(widget_info['var'].get())
```

### 4. 参数重置 (`reset_strategy_params`)

**修改前**：所有参数转换为字符串
```python
widget_info['var'].set(str(widget_info['default']))
```

**修改后**：根据类型分别设置
```python
if widget_info.get('is_boolean', False):
    widget_info['var'].set(widget_info['default'])  # 直接设置布尔值
else:
    widget_info['var'].set(str(widget_info['default']))  # 字符串
```

## 📊 效果对比

### 修复前
```
[use_ai] [True        ] [None-None]  ❌ 错误：无法验证
```

### 修复后
```
[use_ai] [☑]  (True/False)  ✅ 正确：复选框
```

## 🎯 影响范围

这个修复使GUI能够正确处理所有布尔类型参数，包括：

- **AI Sentiment Strategy**: `use_ai` 参数
- **未来可能添加的策略**: 任何布尔类型配置

## 📝 使用示例

现在在GUI中选择 "AI Sentiment Strategy" 时：

1. ✅ `rsi_period` - 显示为输入框（数值参数）
2. ✅ `sma_fast` - 显示为输入框（数值参数）
3. ✅ `sma_slow` - 显示为输入框（数值参数）
4. ✅ `analysis_frequency` - 显示为输入框（整数参数）
5. ✅ `confidence_threshold` - 显示为输入框（浮点数参数）
6. ✅ `use_ai` - 显示为复选框（布尔参数） ⭐ **NEW!**

## 🔧 技术细节

### widget_info 结构扩展

**修改前**:
```python
{
    'var': tk.StringVar,
    'min': float,
    'max': float,
    'default': any
}
```

**修改后**:
```python
{
    'var': tk.StringVar | tk.BooleanVar,
    'min': float,
    'max': float,
    'default': any,
    'is_boolean': bool  # 新增标识
}
```

## ✅ 测试检查清单

- [x] 布尔参数显示为复选框
- [x] 数值参数显示为输入框
- [x] 参数获取返回正确类型
- [x] 参数验证不报错
- [x] 参数重置正常工作
- [x] Save/Load参数功能正常
- [x] 回测能正确接收布尔参数

---

**修复日期**: 2025-01-15
**影响文件**: `gui.py`
**修改行数**: ~50行
