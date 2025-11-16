#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import yaml
import json
import re
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
import logging

logger = logging.getLogger(__name__)

class AccuracyExtractor:
    """智能准确率提取器，支持多种模型存储格式"""
    
    def __init__(self, models_root: str = None):
        """
        初始化准确率提取器
        
        Args:
            models_root: 模型存储根目录，默认为当前项目的models目录
        """
        if models_root is None:
            # 获取当前文件所在目录，向上找到models目录
            current_dir = Path(__file__).parent
            while current_dir.name != 'mlplateform' and current_dir.parent != current_dir:
                current_dir = current_dir.parent
            self.models_root = current_dir / 'models'
        else:
            self.models_root = Path(models_root)
        
        logger.info(f"模型根目录: {self.models_root}")
    
    def extract_accuracy_from_model(self, model_path: str) -> Optional[Dict[str, Any]]:
        """
        从模型路径中提取准确率信息
        
        Args:
            model_path: 模型路径
            
        Returns:
            包含准确率信息的字典，如果未找到则返回None
        """
        model_path = Path(model_path)
        
        # 尝试多种提取方法
        extractors = [
            self._extract_from_mlflow_format,
            self._extract_from_meta_yaml,
            self._extract_from_accuracy_file,
            self._extract_from_model_files
        ]
        
        for extractor in extractors:
            try:
                result = extractor(model_path)
                if result:
                    logger.info(f"使用 {extractor.__name__} 成功提取准确率: {result}")
                    return result
            except Exception as e:
                logger.warning(f"使用 {extractor.__name__} 提取失败: {e}")
                continue
        
        logger.warning(f"无法从模型路径提取准确率: {model_path}")
        return None
    
    def _extract_from_mlflow_format(self, model_path: Path) -> Optional[Dict[str, Any]]:
        """从MLflow格式中提取准确率"""
        # 查找metrics目录下的accuracy文件
        metrics_dir = model_path / 'metrics'
        if metrics_dir.exists():
            accuracy_file = metrics_dir / 'accuracy'
            if accuracy_file.exists():
                try:
                    with open(accuracy_file, 'r') as f:
                        content = f.read().strip()
                        # 处理多列数据格式，提取第二列（准确率）
                        lines = content.split('\n')
                        for line in lines:
                            if line.strip():
                                parts = line.strip().split()
                                if len(parts) >= 2:
                                    try:
                                        accuracy_value = float(parts[1])
                                        if 0 <= accuracy_value <= 1:
                                            return {
                                                'accuracy': accuracy_value,
                                                'source': 'mlflow_metrics',
                                                'file_path': str(accuracy_file)
                                            }
                                    except ValueError:
                                        continue
                except Exception as e:
                    logger.warning(f"读取MLflow accuracy文件失败: {e}")
        
        return None
    
    def _extract_from_meta_yaml(self, model_path: Path) -> Optional[Dict[str, Any]]:
        """从meta.yaml文件中提取准确率"""
        meta_file = model_path / 'meta.yaml'
        if meta_file.exists():
            try:
                with open(meta_file, 'r', encoding='utf-8') as f:
                    meta_data = yaml.safe_load(f)
                
                # 尝试从不同字段中提取准确率
                accuracy = self._find_accuracy_in_dict(meta_data)
                if accuracy is not None:
                    return {
                        'accuracy': accuracy,
                        'source': 'meta_yaml',
                        'file_path': str(meta_file)
                    }
            except Exception as e:
                logger.warning(f"读取meta.yaml失败: {e}")
        
        return None
    
    def _extract_from_accuracy_file(self, model_path: Path) -> Optional[Dict[str, Any]]:
        """从accuracy文件中提取准确率"""
        # 查找各种可能的准确率文件
        accuracy_files = [
            model_path / 'accuracy.txt',
            model_path / 'accuracy.json',
            model_path / 'metrics.json',
            model_path / 'results.json'
        ]
        
        for acc_file in accuracy_files:
            if acc_file.exists():
                try:
                    if acc_file.suffix == '.json':
                        with open(acc_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        accuracy = self._find_accuracy_in_dict(data)
                        if accuracy is not None:
                            return {
                                'accuracy': accuracy,
                                'source': 'accuracy_file',
                                'file_path': str(acc_file)
                            }
                    else:
                        # 文本文件，尝试提取数字
                        with open(acc_file, 'r', encoding='utf-8') as f:
                            content = f.read()
                        accuracy = self._extract_accuracy_from_text(content)
                        if accuracy is not None:
                            return {
                                'accuracy': accuracy,
                                'source': 'accuracy_file',
                                'file_path': str(acc_file)
                            }
                except Exception as e:
                    logger.warning(f"读取准确率文件失败 {acc_file}: {e}")
        
        return None
    
    def _extract_from_model_files(self, model_path: Path) -> Optional[Dict[str, Any]]:
        """从模型文件中提取准确率"""
        # 查找可能的模型文件
        model_files = [
            model_path / 'model.pkl',
            model_path / 'model.joblib',
            model_path / 'model.h5',
            model_path / 'model.pt',
            model_path / 'accuracy'
        ]
        
        for model_file in model_files:
            if model_file.exists():
                # 尝试从文件名或相邻文件中提取准确率
                parent_dir = model_file.parent
                for file_path in parent_dir.glob('*'):
                    if file_path.is_file() and file_path.name != model_file.name:
                        try:
                            if file_path.suffix in ['.txt', '.log']:
                                with open(file_path, 'r', encoding='utf-8') as f:
                                    content = f.read()
                                accuracy = self._extract_accuracy_from_text(content)
                                if accuracy is not None:
                                    return {
                                        'accuracy': accuracy,
                                        'source': 'model_adjacent_file',
                                        'file_path': str(file_path)
                                    }
                        except Exception as e:
                            continue
        
        return None
    
    def _find_accuracy_in_dict(self, data: Any, path: str = "") -> Optional[float]:
        """递归查找字典中的准确率值"""
        if isinstance(data, dict):
            # 检查常见的准确率字段名
            accuracy_fields = ['accuracy', 'acc', 'score', 'test_accuracy', 'val_accuracy', 'train_accuracy']
            for field in accuracy_fields:
                if field in data:
                    value = data[field]
                    if isinstance(value, (int, float)) and 0 <= value <= 1:
                        return float(value)
                    elif isinstance(value, str):
                        # 尝试从字符串中提取数字
                        extracted = self._extract_accuracy_from_text(value)
                        if extracted is not None:
                            return extracted
            
            # 递归查找嵌套字典
            for key, value in data.items():
                result = self._find_accuracy_in_dict(value, f"{path}.{key}")
                if result is not None:
                    return result
        
        elif isinstance(data, list):
            # 检查列表中的每个元素
            for i, item in enumerate(data):
                result = self._find_accuracy_in_dict(item, f"{path}[{i}]")
                if result is not None:
                    return result
        
        return None
    
    def _extract_accuracy_from_text(self, text: str) -> Optional[float]:
        """从文本中提取准确率数值"""
        # 匹配各种准确率格式
        patterns = [
            r'accuracy[:\s]*([0-9]*\.?[0-9]+)',  # accuracy: 0.95
            r'acc[:\s]*([0-9]*\.?[0-9]+)',       # acc: 0.95
            r'score[:\s]*([0-9]*\.?[0-9]+)',     # score: 0.95
            r'([0-9]*\.?[0-9]+)%',               # 95%
            r'([0-9]*\.?[0-9]+)',                # 0.95
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    value = float(match)
                    # 如果是百分比格式，转换为小数
                    if '%' in text and value > 1:
                        value = value / 100
                    if 0 <= value <= 1:
                        return value
                except ValueError:
                    continue
        
        return None
    
    def scan_all_models(self) -> List[Dict[str, Any]]:
        """
        扫描所有模型并提取准确率信息
        
        Returns:
            包含所有模型准确率信息的列表
        """
        results = []
        
        if not self.models_root.exists():
            logger.warning(f"模型根目录不存在: {self.models_root}")
            return results
        
        # 遍历所有模型目录
        for model_dir in self.models_root.rglob('*'):
            if model_dir.is_dir() and self._is_model_directory(model_dir):
                try:
                    accuracy_info = self.extract_accuracy_from_model(str(model_dir))
                    if accuracy_info:
                        results.append({
                            'model_path': str(model_dir),
                            'accuracy_info': accuracy_info
                        })
                except Exception as e:
                    logger.warning(f"处理模型目录失败 {model_dir}: {e}")
        
        logger.info(f"扫描完成，找到 {len(results)} 个包含准确率的模型")
        return results
    
    def _is_model_directory(self, path: Path) -> bool:
        """判断是否为模型目录"""
        # 检查是否包含模型相关文件
        model_indicators = [
            'meta.yaml', 'model.pkl', 'model.joblib', 'model.h5', 
            'model.pt', 'model.pth', 'metrics', 'artifacts'
        ]
        
        for indicator in model_indicators:
            if (path / indicator).exists():
                return True
        
        return False
    
    def update_version_metadata(self, db_connection) -> int:
        """
        更新版本元数据表中的准确率信息
        
        Args:
            db_connection: 数据库连接
            
        Returns:
            更新的记录数
        """
        updated_count = 0
        
        try:
            cursor = db_connection.cursor()
            
            # 获取所有版本记录
            cursor.execute("""
                SELECT id, version_id, file_path 
                FROM version_metadata 
                WHERE accuracy_metrics IS NULL OR accuracy_metrics = ''
            """)
            
            versions = cursor.fetchall()
            logger.info(f"找到 {len(versions)} 个需要更新准确率的版本")
            
            for version in versions:
                version_id = version['id']
                file_path = version['file_path']
                
                if file_path and os.path.exists(file_path):
                    try:
                        accuracy_info = self.extract_accuracy_from_model(file_path)
                        if accuracy_info:
                            # 更新数据库
                            cursor.execute("""
                                UPDATE version_metadata 
                                SET accuracy_metrics = %s 
                                WHERE id = %s
                            """, (json.dumps(accuracy_info), version_id))
                            
                            updated_count += 1
                            logger.info(f"更新版本 {version_id} 的准确率: {accuracy_info}")
                    except Exception as e:
                        logger.warning(f"更新版本 {version_id} 失败: {e}")
            
            db_connection.commit()
            logger.info(f"成功更新 {updated_count} 个版本的准确率信息")
            
        except Exception as e:
            logger.error(f"更新版本元数据失败: {e}")
            db_connection.rollback()
        finally:
            cursor.close()
        
        return updated_count 