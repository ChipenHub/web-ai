import pandas as pd
import argparse


def clean_missing_values(input_path, output_path, strategy='mean', fill_value=None):
    """清洗数据集中的缺失值，带默认参数"""
    # 读取数据集
    df = pd.read_csv(input_path)
    print(f"原始数据集形状: {df.shape}")

    # 根据策略处理缺失值
    if strategy == 'drop':
        df_cleaned = df.dropna()
        print(f"已删除包含缺失值的行，新形状: {df_cleaned.shape}")
    elif strategy in ['mean', 'median', 'mode']:
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                if strategy == 'mean':
                    fill_val = df[col].mean()
                elif strategy == 'median':
                    fill_val = df[col].median()
                else:  # mode
                    fill_val = df[col].mode()[0]

                df[col] = df[col].fillna(fill_val)
        df_cleaned = df
    elif strategy == 'custom' and fill_value is not None:
        df_cleaned = df.fillna(fill_value)
    else:
        raise ValueError(f"不支持的策略: {strategy}")

    # 保存清洗后的数据集
    df_cleaned.to_csv(output_path, index=False)
    print(f"清洗完成，结果已保存至 {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='清洗数据集中的缺失值')
    parser.add_argument('--input', required=True, help='输入数据集的路径')
    parser.add_argument('--output', required=True, help='清洗后数据集的输出路径')
    parser.add_argument('--strategy', default='mean',  # 设置默认值
                        choices=['drop', 'mean', 'median', 'mode', 'custom'],
                        help='缺失值处理策略 (默认: mean)')
    parser.add_argument('--fill-value', help='当策略为custom时的填充值 (默认: 无)')

    args = parser.parse_args()
    clean_missing_values(
        input_path=args.input,
        output_path=args.output,
        strategy=args.strategy,
        fill_value=args.fill_value
    )
