import pandas as pd


def data_cleaning(input_path, output_path):
    try:
        # 读取文件
        if input_path.endswith('.csv'):
            data = pd.read_csv(input_path)
        elif input_path.endswith('.xls') or input_path.endswith('.xlsx'):
            data = pd.ExcelFile(input_path).parse()
        else:
            raise ValueError("不支持的文件格式")

        # 处理缺失值，这里简单地删除包含缺失值的行，你可以根据需求调整
        data = data.dropna()

        # 处理重复值
        data = data.drop_duplicates()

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
    input_file_path = input("请输入要清洗的数据文件路径: ")
    output_file_path = input("请输入清洗后数据的保存路径: ")
    data_cleaning(input_file_path, output_file_path)