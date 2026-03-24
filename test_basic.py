# 测试基本的Python功能
print("测试基本Python功能...")

# 测试日期时间模块
print("\n测试日期时间模块...")
try:
    from datetime import datetime, date
    print(f"当前日期: {date.today()}")
    print(f"当前时间: {datetime.now()}")
    print("日期时间模块导入成功")
except Exception as e:
    print(f"日期时间模块导入错误: {e}")

# 测试SQLite模块
print("\n测试SQLite模块...")
try:
    import sqlite3
    conn = sqlite3.connect(':memory:')
    print("SQLite模块导入成功")
    conn.close()
except Exception as e:
    print(f"SQLite模块导入错误: {e}")

# 测试Tkinter模块
print("\n测试Tkinter模块...")
try:
    import tkinter as tk
    print("Tkinter模块导入成功")
except Exception as e:
    print(f"Tkinter模块导入错误: {e}")

# 测试ttk模块
print("\n测试ttk模块...")
try:
    from tkinter import ttk
    print("ttk模块导入成功")
except Exception as e:
    print(f"ttk模块导入错误: {e}")

print("\n测试完成")
