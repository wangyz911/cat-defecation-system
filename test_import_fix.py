import pandas as pd
from datetime import datetime, date

# 模拟Excel数据结构，包含各种边缘情况
mock_data = {
    '日期': ['2026-01-21', '2026-01-20', '2026-01-19', None],
    '时间': ['22:54:59', '22:54:59', '22:54:59', '10:00:00'],
    '间隔(小时)': [0.0, 0.0, 0.0, 'nan'],
    '硬度': ['nan', '偏硬', '偏硬', '正常'],
    '量': ['nan', '一般量', '一般量', '少量'],
    '单次评分': [1.0, 1.0, 1.0, 0.5],
    '当日总量': [0.0, 1.0, 1.0, 2.0],
    '近2 日总量': [1.0, 2.0, 2.0, 3.0],  # 注意空格
    '风险指数': [0.0, 0.618055555, 0.079816666, -0.5],
    '黏液': ['否', '否', '是', '1'],
    '呕吐': ['nan', 'nan', '无', None],
    '3350剂量': [0.0, 0.0, 0.0, 5.0],
    '鱼油': [0.0, 0.0, 0.0, 1.0],
    '西沙必利': [0.0, 0.0, 0.0, 0.5],
    '备注': ['', '测试', None, '详细备注']
}

# 创建测试DataFrame
df = pd.DataFrame(mock_data)

print("测试数据:")
print(df)
print("\n列名:", list(df.columns))

print("\n\n测试修复后的导入逻辑:")

for index, row in df.iterrows():
    print(f"\n第{index+1}行:")
    
    # 处理日期
    date_val = row.get('日期')
    if pd.notna(date_val):
        date_str = str(date_val)
        if isinstance(date_val, pd.Timestamp):
            date_str = date_val.strftime('%Y-%m-%d')
    else:
        date_str = date.today().strftime('%Y-%m-%d')
    
    # 处理时间
    time_val = row.get('时间')
    if pd.notna(time_val):
        time_str = str(time_val)
        if isinstance(time_val, pd.Timestamp):
            time_str = time_val.strftime('%H:%M:%S')
    else:
        time_str = datetime.now().strftime('%H:%M:%S')
    
    # 处理间隔(小时)
    interval_val = row.get('间隔(小时)')
    if pd.notna(interval_val) and interval_val != 'nan':
        try:
            interval_hours = float(interval_val)
        except:
            interval_hours = 0.0
    else:
        interval_hours = 0.0
    
    # 处理硬度
    hardness_val = row.get('硬度')
    if pd.notna(hardness_val) and hardness_val != 'nan':
        hardness = str(hardness_val)
    else:
        hardness = '正常'
    
    # 处理量
    amount_val = row.get('量')
    if pd.notna(amount_val) and amount_val != 'nan':
        amount = str(amount_val)
    else:
        amount = ''
    
    # 处理单次评分
    single_score_val = row.get('单次评分')
    if pd.notna(single_score_val) and single_score_val != 'nan':
        try:
            single_score = float(single_score_val)
        except:
            single_score = 1.0
    else:
        single_score = 1.0
    
    # 处理当日总量
    daily_total_val = row.get('当日总量')
    if pd.notna(daily_total_val) and daily_total_val != 'nan':
        try:
            daily_total = float(daily_total_val)
        except:
            daily_total = 1.0
    else:
        daily_total = 1.0
    
    # 处理近2日总量 (处理空格情况)
    two_day_total_val = row.get('近2日总量')
    if pd.isna(two_day_total_val):
        two_day_total_val = row.get('近2 日总量')
    if pd.notna(two_day_total_val) and two_day_total_val != 'nan':
        try:
            two_day_total = float(two_day_total_val)
        except:
            two_day_total = 1.0
    else:
        two_day_total = 1.0
    
    # 处理风险指数
    risk_index_val = row.get('风险指数')
    if pd.notna(risk_index_val) and risk_index_val != 'nan':
        try:
            risk_index = float(risk_index_val)
        except:
            risk_index = 0.0
    else:
        risk_index = 0.0
    
    # 处理黏液 (转换是/否为1/0)
    mucus_val = row.get('黏液')
    if pd.notna(mucus_val):
        mucus_str = str(mucus_val)
        if mucus_str in ['是', '1', 'True', 'true']:
            mucus = 1
        else:
            mucus = 0
    else:
        mucus = 0
    
    # 处理呕吐
    vomiting_val = row.get('呕吐')
    if pd.notna(vomiting_val) and vomiting_val != 'nan':
        vomiting = str(vomiting_val)
    else:
        vomiting = ''
    
    # 处理3350剂量
    dose_3350_val = row.get('3350剂量')
    if pd.notna(dose_3350_val) and dose_3350_val != 'nan':
        try:
            dose_3350 = float(dose_3350_val)
        except:
            dose_3350 = 0.0
    else:
        dose_3350 = 0.0
    
    # 处理鱼油
    fish_oil_val = row.get('鱼油')
    if pd.notna(fish_oil_val) and fish_oil_val != 'nan':
        try:
            fish_oil = float(fish_oil_val)
        except:
            fish_oil = 0.0
    else:
        fish_oil = 0.0
    
    # 处理西沙必利
    cisapride_val = row.get('西沙必利')
    if pd.notna(cisapride_val) and cisapride_val != 'nan':
        try:
            cisapride = float(cisapride_val)
        except:
            cisapride = 0.0
    else:
        cisapride = 0.0
    
    # 处理备注
    notes_val = row.get('备注')
    if pd.notna(notes_val):
        notes = str(notes_val)
    else:
        notes = ''
    
    record = {
        'date': date_str,
        'time': time_str,
        'interval_hours': interval_hours,
        'hardness': hardness,
        'amount': amount,
        'single_score': single_score,
        'daily_total': daily_total,
        'two_day_total': two_day_total,
        'risk_index': risk_index,
        'mucus': mucus,
        'vomiting': vomiting,
        'dose_3350': dose_3350,
        'fish_oil': fish_oil,
        'cisapride': cisapride,
        'notes': notes
    }
    
    print(f"  处理后记录: {record}")
    print(f"  日期: {date_str}")
    print(f"  时间: {time_str}")
    print(f"  硬度: {hardness}")
    print(f"  量: {amount}")
    print(f"  黏液: {mucus} (原值: {mucus_val})")
    print(f"  近2日总量: {two_day_total}")

print("\n\n测试完成！")