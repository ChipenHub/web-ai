import pandas as pd
import numpy as np
import argparse

def clean_outliers(input_path, output_path, std_threshold=3.0, columns=None):
    """清洗数据集中的异常值，带默认参数"""
    # 读取数据集
    df = pd.read_csv(input_path)
    print(f"原始数据集形状: {df.shape}")
    
    # 确定需要检查的列
    if columns:
        columns_to_check = columns.split(',')
    else:
        columns_to_check = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    
    # 复制数据集用于清洗
    df_cleaned = df.copy()
    
    # 对每列进行异常值处理
    for col in columns_to_check:
        if col not in df.columns:
            print(f"警告: 列 {col} 不存在于数据集中，将跳过")
            continue
            
        mean = df[col].mean()
        std = df[col].std()
        lower_bound = mean - std_threshold * std
        upper_bound = mean + std_threshold * std
        
        # 移除异常值
        df_cleaned = df_cleaned[(df_cleaned[col] >= lower_bound) & (df_cleaned[col] <= upper_bound)]
    
    print(f"异常值处理完成，新数据集形状: {df_cleaned.shape}")
    df_cleaned.to_csv(output_path, index=False)
    print(f"清洗完成，结果已保存至 {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='清洗数据集中的异常值')
    parser.add_argument('--input', required=True, help='输入数据集的路径')
    parser.add_argument('--output', required=True, help='清洗后数据集的输出路径')
    parser.add_argument('--std-threshold', type=float, default=3.0,  # 设置默认值
                      help='标准差阈值 (默认: 3.0)')
    parser.add_argument('--columns', help='需要检查异常值的列，用逗号分隔 (默认: 所有数值列)')
    
    args = parser.parse_args()
    clean_outliers(
        input_path=args.input,
        output_path=args.output,
        std_threshold=args.std_threshold,
        columns=args.columns
    )