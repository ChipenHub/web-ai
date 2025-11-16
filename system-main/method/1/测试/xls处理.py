import pandas as pd
import numpy as np
import os
import argparse
from datetime import datetime

def clean_xls_file(input_file, output_file, **kwargs):
    """
    清洗XLS文件的函数
    
    参数:
    input_file: 输入的XLS文件路径
    output_file: 输出的清洗后文件路径
    kwargs: 可选参数，用于指定清洗选项
    """
    try:
        # 读取XLS文件
        df = pd.read_excel(input_file, engine='xlrd')  # 使用xlrd引擎读取xls文件
        print(f"成功读取文件: {input_file}")
        print(f"原始数据形状: {df.shape}")
        
        # 1. 处理重复行
        if kwargs.get('drop_duplicates', True):
            initial_rows = df.shape[0]
            df = df.drop_duplicates()
            dropped = initial_rows - df.shape[0]
            if dropped > 0:
                print(f"已移除 {dropped} 行重复数据")
        
        # 2. 处理缺失值
        # 显示每列缺失值统计
        missing_values = df.isnull().sum()
        print("\n每列缺失值统计:")
        print(missing_values[missing_values > 0])
        
        # 根据指定策略处理缺失值
        missing_strategy = kwargs.get('missing_strategy', 'drop')
        
        if missing_strategy == 'drop':
            # 删除包含缺失值的行
            df = df.dropna()
            print(f"已删除包含缺失值的行，剩余 {df.shape[0]} 行数据")
        elif missing_strategy == 'fill':
            # 填充缺失值
            # 对数值型列使用均值填充
            numeric_cols = df.select_dtypes(include=['number']).columns
            df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
            
            # 对字符串列使用众数或特定值填充
            object_cols = df.select_dtypes(include=['object']).columns
            for col in object_cols:
                if df[col].nunique() < 10:  # 类别型数据
                    df[col] = df[col].fillna(df[col].mode()[0])
                else:  # 长文本数据
                    df[col] = df[col].fillna(kwargs.get('text_fill', 'Unknown'))
            
            print("已填充缺失值")
        
        # 3. 数据类型转换和标准化
        # 尝试将日期列转换为标准日期格式
        date_cols = kwargs.get('date_columns', [])
        for col in date_cols:
            if col in df.columns:
                try:
                    df[col] = pd.to_datetime(df[col])
                    print(f"已将列 '{col}' 转换为日期格式")
                except:
                    print(f"警告: 无法将列 '{col}' 转换为日期格式")
        
        # 去除字符串列的前后空格
        str_cols = df.select_dtypes(include=['object']).columns
        df[str_cols] = df[str_cols].apply(lambda x: x.str.strip() if x.dtype == "object" else x)
        
        # 4. 处理异常值（针对数值列）
        if kwargs.get('handle_outliers', False):
            numeric_cols = df.select_dtypes(include=['number']).columns
            for col in numeric_cols:
                # 使用IQR方法检测异常值
                q1 = df[col].quantile(0.25)
                q3 = df[col].quantile(0.75)
                iqr = q3 - q1
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                # 可以选择替换或删除异常值
                if kwargs.get('outlier_strategy', 'cap') == 'cap':
                    df[col] = np.where(df[col] < lower_bound, lower_bound, df[col])
                    df[col] = np.where(df[col] > upper_bound, upper_bound, df[col])
                    print(f"已处理列 '{col}' 的异常值（截断方法）")
                elif kwargs.get('outlier_strategy', 'cap') == 'remove':
                    initial_count = df.shape[0]
                    df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
                    removed = initial_count - df.shape[0]
                    print(f"已移除列 '{col}' 的 {removed} 个异常值")
        
        # 5. 保存清洗后的数据
        # 确保输出目录存在
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        df.to_excel(output_file, index=False, engine='openpyxl')
        print(f"\n清洗完成！已保存到: {output_file}")
        print(f"清洗后数据形状: {df.shape}")
        
        return df
    
    except Exception as e:
        print(f"处理文件时出错: {str(e)}")
        return None

if __name__ == "__main__":
    # 设置命令行参数解析
    parser = argparse.ArgumentParser(description='清洗XLS格式的数据集')
    parser.add_argument('--input', required=True, help='输入数据集的路径')
    parser.add_argument('--output', required=True, help='清洗后数据集的输出路径')
    parser.add_argument('--missing-strategy', choices=['drop', 'fill'], default='drop', 
                      help='缺失值处理策略：drop（删除）或fill（填充），默认是drop')
    parser.add_argument('--handle-outliers', action='store_true', 
                      help='是否处理异常值，默认不处理')
    parser.add_argument('--outlier-strategy', choices=['cap', 'remove'], default='cap',
                      help='异常值处理策略：cap（截断）或remove（删除），默认是cap')
    parser.add_argument('--date-columns', nargs='*', default=[],
                      help='需要转换为日期格式的列名，多个列名用空格分隔')
    
    args = parser.parse_args()
    
    # 调用清洗函数
    clean_xls_file(
        input_file=args.input,
        output_file=args.output,
        missing_strategy=args.missing_strategy,
        handle_outliers=args.handle_outliers,
        outlier_strategy=args.outlier_strategy,
        date_columns=args.date_columns
    )