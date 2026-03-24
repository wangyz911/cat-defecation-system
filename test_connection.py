import sqlite3
import os

# 测试数据库连接
print("测试数据库连接...")
try:
    conn = sqlite3.connect('cat_defecation.db')
    cursor = conn.cursor()
    print("数据库连接成功")
    
    # 测试创建表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS defecation_records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        interval_hours REAL,
        hardness TEXT,
        amount TEXT,
        single_score REAL,
        daily_total REAL,
        two_day_total REAL,
        risk_index REAL,
        mucus INTEGER,
        vomiting TEXT,
        dose_3350 REAL,
        fish_oil REAL,
        cisapride REAL,
        notes TEXT
    )
    ''')
    conn.commit()
    print("表创建成功")
    
    conn.close()
except Exception as e:
    print(f"数据库错误: {e}")

# 测试模型导入
print("\n测试模型导入...")
try:
    from models import DefecationRecord
    print("模型导入成功")
    
    # 测试创建模型实例
    record_model = DefecationRecord()
    print("模型实例创建成功")
except Exception as e:
    print(f"模型导入错误: {e}")
    import traceback
    traceback.print_exc()
