import pandas as pd
import os

# 测试Excel文件读取
def test_excel_reading():
    # 假设Excel文件在同一目录
    excel_files = [f for f in os.listdir('.') if f.endswith('.xlsx') or f.endswith('.xls')]
    
    if not excel_files:
        print("没有找到Excel文件")
        return
    
    file_path = excel_files[0]
    print(f"测试读取文件: {file_path}")
    
    try:
        df = pd.read_excel(file_path)
        print(f"\n成功读取文件，共{len(df)}行")
        print(f"\n列名: {list(df.columns)}")
        
        # 显示前5行数据
        print("\n前5行数据:")
        print(df.head())
        
        # 检查数据类型
        print("\n数据类型:")
        print(df.dtypes)
        
        # 检查NaN值
        print("\nNaN值统计:")
        print(df.isnull().sum())
        
    except Exception as e:
        print(f"读取错误: {e}")

if __name__ == "__main__":
    test_excel_reading()