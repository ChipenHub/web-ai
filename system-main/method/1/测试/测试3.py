import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import argparse
import os
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_data(file_path):
    """加载银行数据集"""
    try:
        logger.info(f"加载数据: {file_path}")
        # 尝试不同的分隔符，因为bank数据集有时用逗号，有时用分号
        if ',' in open(file_path).readline():
            df = pd.read_csv(file_path)
        else:
            df = pd.read_csv(file_path, sep=';')
        logger.info(f"数据加载完成，形状: {df.shape}")
        return df
    except Exception as e:
        logger.error(f"数据加载失败: {str(e)}")
        raise

def explore_data(df, output_dir):
    """探索性数据分析"""
    logger.info("开始探索性数据分析")
    
    # 创建输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 基本信息
    with open(os.path.join(output_dir, 'data_info.txt'), 'w') as f:
        f.write("数据集基本信息:\n")
        df.info(buf=f)
        f.write("\n\n数据集描述统计:\n")
        f.write(str(df.describe(include='all')))
    
    # 缺失值检查
    missing_values = df.isnull().sum()
    missing_values.to_csv(os.path.join(output_dir, 'missing_values.csv'))
    
    # 目标变量分布
    plt.figure(figsize=(10, 6))
    sns.countplot(x=df.columns[-1], data=df)
    plt.title(f'目标变量 {df.columns[-1]} 分布')
    plt.savefig(os.path.join(output_dir, 'target_distribution.png'))
    plt.close()
    
    # 数值型变量相关性分析
    numeric_cols = df.select_dtypes(include=['number']).columns
    plt.figure(figsize=(12, 10))
    corr = df[numeric_cols].corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt='.2f')
    plt.title('数值变量相关性矩阵')
    plt.savefig(os.path.join(output_dir, 'correlation_matrix.png'))
    plt.close()
    
    # 数值变量分布
    for col in numeric_cols[:5]:  # 只绘制前5个数值变量，避免太多图
        plt.figure(figsize=(10, 6))
        sns.histplot(df[col], kde=True)
        plt.title(f'{col} 分布')
        plt.savefig(os.path.join(output_dir, f'{col}_distribution.png'))
        plt.close()
    
    logger.info("探索性数据分析完成")

def preprocess_data(df, test_size=0.2, random_state=42):
    """数据预处理"""
    logger.info("开始数据预处理")
    
    # 分离特征和目标变量（假设最后一列是目标变量）
    X = df.iloc[:, :-1]
    y = df.iloc[:, -1]
    
    # 将目标变量转换为数值（如果是字符串）
    if y.dtype == 'object':
        y = y.map({'yes': 1, 'no': 0})
    
    # 区分数值型和分类型特征
    numeric_features = X.select_dtypes(include=['number']).columns.tolist()
    categorical_features = X.select_dtypes(include=['object']).columns.tolist()
    
    logger.info(f"数值型特征: {numeric_features}")
    logger.info(f"分类型特征: {categorical_features}")
    
    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    
    # 创建预处理管道
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(drop='first', handle_unknown='ignore'), categorical_features)
        ])
    
    # 拟合预处理管道
    X_train_processed = preprocessor.fit_transform(X_train)
    X_test_processed = preprocessor.transform(X_test)
    
    logger.info("数据预处理完成")
    return X_train_processed, X_test_processed, y_train, y_test, preprocessor

def train_model(X_train, y_train, C=1.0, random_state=42):
    """训练逻辑回归模型"""
    logger.info(f"开始训练模型，C={C}")
    model = LogisticRegression(C=C, random_state=random_state, max_iter=1000)
    model.fit(X_train, y_train)
    logger.info("模型训练完成")
    return model

def evaluate_model(model, X_test, y_test, output_dir):
    """评估模型性能"""
    logger.info("开始模型评估")
    
    # 创建输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 预测
    y_pred = model.predict(X_test)
    
    # 计算准确率
    accuracy = accuracy_score(y_test, y_pred)
    logger.info(f"模型准确率: {accuracy:.4f}")
    
    # 保存评估报告
    report = classification_report(y_test, y_pred)
    with open(os.path.join(output_dir, 'classification_report.txt'), 'w') as f:
        f.write("分类报告:\n")
        f.write(report)
    
    # 混淆矩阵
    plt.figure(figsize=(10, 8))
    cm = confusion_matrix(y_test, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['No', 'Yes'], 
                yticklabels=['No', 'Yes'])
    plt.xlabel('预测值')
    plt.ylabel('真实值')
    plt.title('混淆矩阵')
    plt.savefig(os.path.join(output_dir, 'confusion_matrix.png'))
    plt.close()
    
    return accuracy

def main(args):
    """主函数"""
    try:
        # 加载数据
        df = load_data(args.input)
        
        # 探索性数据分析
        explore_dir = os.path.join(args.output, 'exploration')
        explore_data(df, explore_dir)
        
        # 数据预处理
        X_train, X_test, y_train, y_test, preprocessor = preprocess_data(
            df, test_size=args.test_size, random_state=args.random_state
        )
        
        # 训练模型
        model = train_model(
            X_train, y_train, C=args.reg_param, random_state=args.random_state
        )
        
        # 评估模型
        eval_dir = os.path.join(args.output_dir, 'evaluation')
        accuracy = evaluate_model(model, X_test, y_test, eval_dir)
        
        logger.info(f"处理完成！所有结果已保存到 {args.output_dir}")
        logger.info(f"模型最终准确率: {accuracy:.4f}")
        
    except Exception as e:
        logger.error(f"处理过程中发生错误: {str(e)}", exc_info=True)

if __name__ == "__main__":
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='银行数据集处理和建模工具')
    
    # 必要参数
    parser.add_argument('--input', required=True, help='输入数据集的路径')
    parser.add_argument('--output', required=True, help='清洗后数据集的输出路径')
    
    # 可选参数
    parser.add_argument('--test_size', type=float, default=0.2, 
                      help='测试集比例，默认0.2')
    parser.add_argument('--random_state', type=int, default=42, 
                      help='随机种子，默认42')
    parser.add_argument('--reg_param', type=float, default=1.0, 
                      help='逻辑回归正则化参数C，默认1.0')
    
    args = parser.parse_args()
    
    # 调用主函数
    main(args)
