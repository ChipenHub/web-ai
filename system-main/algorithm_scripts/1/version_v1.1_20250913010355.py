def algorithm(data):
    # 支持时间序列数据
    return [sum(data[i:i+3])/3 for i in range(len(data)-2)]