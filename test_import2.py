import pandas as pd
from datetime import datetime, date

# 模拟Excel数据结构
mock_data = {
    '日期': ['2026-01-21', '2026-01-20', '2026-01-19'],
    '时间': ['22:54:59', '22:54:59', '22:54:59'],
    '间隔(小时)': [0.0, 0.0, 0.0],
    '硬度': ['nan', '偏硬', '偏硬'],
    '量': ['nan', '一般量', '一般量'],
    '单次评分': [1.0, 1.0, 1.0],
    '当日总量': [0.0, 1.0, 1.0],
    '近2日总量': [1.0, 2.0, 2.0],
    '风险指数': [0.0, 0.618055555, 0.079816666],
    '黏液': ['否', '否', '否'],
    '呕吐': ['nan', 'nan', 'nan'],
    '3350剂量': [0.0, 0.0, 0.0],
    '鱼油': [0.0, 0.0, 0.0],
    '西沙必利': [0.0, 0.0, 0.0],
    '备注': ['', '', '']
}

# 创建测试DataFrame
df = pd.DataFrame(mock_data)

print("测试数据:")
print(df)

print("\n列名:", list(df.columns))

print("\n测试导入逻辑:")
for index, row in df.iterrows():
    print(f"\n第{index+1}行:")
    # 测试原始值
    print(f"  日期: {row.get('日期')}")
    print(f"  时间: {row.get('时间')}")
    print(f"  硬度: {row.get('硬度')}")
    print(f"  量: {row.get('量')}")
    print(f"  黏液: {row.get('黏液')}")
    
    # 测试当前导入逻辑
    record = {
        'date': str(row.get('日期', date.today().strftime('%Y-%m-%d'))),
        'time': str(row.get('时间', datetime.now().strftime('%H:%M:%S'))),
        'interval_hours': float(row.get('间隔(小时)', 0)) if pd.notna(row.get('间隔(小时)', 0)) else 0.0,
        'hardness': str(row.get('硬度', '正常')),
        'amount': str(row.get('量', '')),
        'single_score': float(row.get('单次评分', 1.0)) if pd.notna(row.get('单次评分', 1.0)) else 1.0,
        'daily_total': float(row.get('当日总量', 1.0)) if pd.notna(row.get('当日总量', 1.0)) else 1.0,
        'two_day_total': float(row.get('近2日总量', 1.0)) if pd.notna(row.get('近2日总量', 1.0)) else 1.0,
        'risk_index': float(row.get('风险指数', 0.0)) if pd.notna(row.get('风险指数', 0.0)) else 0.0,
        'mucus': int(row.get('黏液', 0)) if pd.notna(row.get('黏液', 0)) else 0,
        'vomiting': str(row.get('呕吐', '')),
        'dose_3350': float(row.get('3350剂量', 0.0)) if pd.notna(row.get('3350剂量', 0.0)) else 0.0,
        'fish_oil': float(row.get('鱼油', 0.0)) if pd.notna(row.get('鱼油', 0.0)) else 0.0,
        'cisapride': float(row.get('西沙必利', 0.0)) if pd.notna(row.get('西沙必利', 0.0)) else 0.0,
        'notes': str(row.get('备注', ''))
    }
    print(f"  处理后记录: {record}")

# 测试黏液字段的转换问题
print("\n测试黏液字段转换:")
test_values = ['是', '否', 'nan', 'NaN', None]
for val in test_values:
    try:
        result = int(val) if pd.notna(val) else 0
        print(f"  '{val}' -> {result}")
    except Exception as e:
        print(f"  '{val}' -> 错误: {e}")