import os

class Config:
    # 算法脚本存储目录
    ALGORITHM_SCRIPT_DIR = os.path.join(os.path.dirname(__file__), 'algorithm_scripts')
    
    # 确保目录存在
    @staticmethod
    def ensure_directories():
        os.makedirs(Config.ALGORITHM_SCRIPT_DIR, exist_ok=True)