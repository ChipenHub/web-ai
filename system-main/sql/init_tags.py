# init_tags.py - 初始化基础标签数据
from db import execute_modify, execute_query, get_db_connection

def init_basic_tags():
    """初始化基础标签数据"""
    basic_tags = [
        '回归算法',
        '分类算法', 
        '聚类算法',
        '降维算法',
        '机器学习',
        '深度学习',
        '神经网络',
        '支持向量机',
        '决策树',
        '随机森林',
        '集成学习',
        '无监督学习',
        '监督学习',
        '强化学习'
    ]
    
    conn = get_db_connection()
    try:
        for tag_name in basic_tags:
            # 检查标签是否已存在
            check_query = "SELECT id FROM tags WHERE name = %s"
            existing = execute_query(check_query, [tag_name], conn=conn, fetchone=True)
            
            if not existing:
                # 插入新标签
                insert_query = "INSERT INTO tags (name) VALUES (%s)"
                execute_modify(insert_query, [tag_name], conn)
                print(f"已添加标签: {tag_name}")
            else:
                print(f"标签已存在: {tag_name}")
                
    except Exception as e:
        print(f"初始化标签失败: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    init_basic_tags()
