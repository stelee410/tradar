"""
GUI 启动脚本
确保环境变量被正确读取
"""

import os
import sys

# 在启动 GUI 前检查环境变量
print("="*80)
print("Environment Check Before Starting GUI")
print("="*80)

# 检查环境变量
api_key = os.getenv('OPENAI_API_KEY')
if api_key:
    print(f"✅ OPENAI_API_KEY is set (length: {len(api_key)})")
    print(f"   First 20 chars: {api_key[:20]}...")
else:
    print("❌ OPENAI_API_KEY is NOT set")
    print("\nTrying to read from system environment...")
    
    # 尝试从系统环境变量读取
    try:
        import winreg
        # 读取用户级环境变量
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment")
        try:
            value, _ = winreg.QueryValueEx(key, "OPENAI_API_KEY")
            os.environ['OPENAI_API_KEY'] = value
            api_key = value
            print(f"✅ Found OPENAI_API_KEY in User environment (length: {len(api_key)})")
        except FileNotFoundError:
            pass
        finally:
            winreg.CloseKey(key)
        
        # 读取系统级环境变量
        if not api_key:
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment")
                try:
                    value, _ = winreg.QueryValueEx(key, "OPENAI_API_KEY")
                    os.environ['OPENAI_API_KEY'] = value
                    api_key = value
                    print(f"✅ Found OPENAI_API_KEY in System environment (length: {len(api_key)})")
                except FileNotFoundError:
                    pass
                finally:
                    winreg.CloseKey(key)
            except PermissionError:
                print("⚠️  Cannot read system environment (requires admin)")
    except ImportError:
        print("⚠️  Cannot read Windows registry (not on Windows or winreg not available)")
    except Exception as e:
        print(f"⚠️  Error reading registry: {e}")

if not api_key:
    print("\n⚠️  WARNING: OPENAI_API_KEY is not set!")
    print("   AI MACD strategy will use default parameters.")
    print("\nTo set the environment variable:")
    print("1. Open PowerShell as Administrator")
    print("2. Run: [System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-key', 'User')")
    print("3. Restart your IDE/editor")

print("="*80)
print("\nStarting GUI...\n")

# 导入并启动 GUI
from gui import main

if __name__ == '__main__':
    main()

