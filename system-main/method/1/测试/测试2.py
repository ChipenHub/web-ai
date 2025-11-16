import pandas as pd
import argparse


def clean_outliers(input_path, output_path, std_threshold=3.0, columns=None):
    try:
        # 读取文件
        if input_path.endswith('.csv'):
            data = pd.read_csv(input_path)
        elif input_path.endswith('.xls') or input_path.endswith('.xlsx'):
            data = pd.ExcelFile(input_path).parse()
        else:
            raise ValueError("不支持的文件格式")

        # 如果用户没有指定列，选择所有数值列
        if columns is None:
            numeric_columns = data.select_dtypes(include='number').columns
        else:
            numeric_columns = columns.split(',')
            numeric_columns = [col.strip() for col in numeric_columns]
            # 检查指定的列是否在数据集中
            for col in numeric_columns:
                if col not in data.columns:
                    raise ValueError(f"列 {col} 不在数据集中")

        # 处理异常值（通过标准差法删除异常值所在行）
        for col in numeric_columns:
            mean = data[col].mean()
            std = data[col].std()
            upper_bound = mean + std_threshold * std
            lower_bound = mean - std_threshold * std
            data = data[(data[col] >= lower_bound) & (data[col] <= upper_bound)]

        # 保存清洗后的数据
        if output_path.endswith('.csv'):
            data.to_csv(output_path, index=False)
        elif output_path.endswith('.xls') or output_path.endswith('.xlsx'):
            data.to_excel(output_path, index=False)
        else:
            raise ValueError("不支持的输出文件格式")

        print("数据清洗完成并保存成功")

    except Exception as e:
        print(f"发生错误: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='清洗数据集中的异常值')
    parser.add_argument('--input', required=True, help='输入数据集的路径')
    parser.add_argument('--output', required=True, help='清洗后数据集的输出路径')
    parser.add_argument('--std-threshold', type=float, default=3.0,
                        help='标准差阈值 (默认: 3.0)')
    parser.add_argument('--columns', help='需要检查异常值的列，用逗号分隔 (默认: 所有数值列)')

    args = parser.parse_args()
    clean_outliers(
        input_path=args.input,
        output_path=args.output,
        std_threshold=args.std_threshold,
        columns=args.columns
    )