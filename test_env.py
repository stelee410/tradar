"""
测试环境变量脚本
用于验证 OPENAI_API_KEY 是否正确设置
"""

import os
import sys

# 设置输出编码为 UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def test_openai_api_key():
    """测试 OPENAI_API_KEY 环境变量"""
    print("="*80)
    print("环境变量测试")
    print("="*80)
    
    # 方法1: 使用 os.getenv
    api_key = os.getenv('OPENAI_API_KEY')
    print(f"\n方法1 - os.getenv('OPENAI_API_KEY'):")
    if api_key:
        print(f"  ✅ 找到环境变量")
        print(f"  值（前20个字符）: {api_key[:20]}...")
        print(f"  长度: {len(api_key)} 字符")
    else:
        print(f"  ❌ 未找到环境变量")
    
    # 方法2: 使用 os.environ
    print(f"\n方法2 - os.environ.get('OPENAI_API_KEY'):")
    api_key2 = os.environ.get('OPENAI_API_KEY')
    if api_key2:
        print(f"  ✅ 找到环境变量")
        print(f"  值（前20个字符）: {api_key2[:20]}...")
    else:
        print(f"  ❌ 未找到环境变量")
    
    # 方法3: 直接访问 os.environ
    print(f"\n方法3 - 'OPENAI_API_KEY' in os.environ:")
    if 'OPENAI_API_KEY' in os.environ:
        print(f"  ✅ 环境变量存在")
        value = os.environ['OPENAI_API_KEY']
        print(f"  值（前20个字符）: {value[:20]}...")
    else:
        print(f"  ❌ 环境变量不存在")
    
    # 显示所有环境变量（包含 OPENAI 的）
    print(f"\n所有包含 'OPENAI' 的环境变量:")
    found = False
    for key, value in os.environ.items():
        if 'OPENAI' in key.upper():
            found = True
            print(f"  {key} = {value[:20]}...")
    if not found:
        print("  （未找到）")
    
    print("\n" + "="*80)
    
    if api_key:
        print("✅ 环境变量设置成功！")
        return True
    else:
        print("❌ 环境变量未设置")
        print("\n设置方法:")
        print("1. 在 PowerShell 中临时设置:")
        print("   $env:OPENAI_API_KEY = 'your-api-key'")
        print("\n2. 永久设置（用户级）:")
        print("   [System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-api-key', 'User')")
        print("\n3. 永久设置（系统级，需要管理员权限）:")
        print("   [System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-api-key', 'Machine')")
        print("\n注意: 设置后需要重启 IDE/编辑器才能生效")
        return False

if __name__ == '__main__':
    test_openai_api_key()

