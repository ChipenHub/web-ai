# app/algorithms/tag_logic.py
from typing import List, Dict, Optional
from db import execute_query, execute_modify, get_db_connection


class TagLogic:
    @staticmethod
    def get_all_tags() -> List[Dict]:
        """获取所有可用标签"""
        query = "SELECT id, name FROM tags ORDER BY name"
        tags = execute_query(query)
        return tags if tags else []

    @staticmethod
    def create_tag(tag_name: str) -> Optional[Dict]:
        """创建新标签"""
        if not tag_name or not tag_name.strip():
            return None
            
        tag_name = tag_name.strip()
        
        # 检查标签是否已存在
        check_query = "SELECT id, name FROM tags WHERE name = %s"
        existing_tag = execute_query(check_query, [tag_name], fetchone=True)
        
        if existing_tag:
            return existing_tag
        
        # 创建新标签
        conn = get_db_connection()
        try:
            insert_query = "INSERT INTO tags (name) VALUES (%s)"
            execute_modify(insert_query, [tag_name], conn)
            
            # 获取新创建的标签
            tag_id = execute_query("SELECT LAST_INSERT_ID() as id", conn=conn, fetchone=True)["id"]
            
            return {
                "id": tag_id,
                "name": tag_name
            }
        except Exception as e:
            print(f"创建标签失败: {str(e)}")
            conn.rollback()
            return None
        finally:
            conn.close()

    @staticmethod
    def get_tag_by_name(tag_name: str) -> Optional[Dict]:
        """根据名称获取标签"""
        query = "SELECT id, name FROM tags WHERE name = %s"
        tag = execute_query(query, [tag_name], fetchone=True)
        return tag

    @staticmethod
    def delete_tag(tag_id: int) -> bool:
        """删除标签（如果未被使用）"""
        # 检查标签是否被使用
        check_query = """
            SELECT COUNT(*) as count FROM algorithm_tags WHERE tag_id = %s
            UNION ALL
            SELECT COUNT(*) as count FROM algorithm_version_tags WHERE tag_id = %s
        """
        results = execute_query(check_query, [tag_id, tag_id])
        
        total_usage = sum(result['count'] for result in results)
        
        if total_usage > 0:
            return False  # 标签正在被使用，不能删除
        
        # 删除标签
        conn = get_db_connection()
        try:
            delete_query = "DELETE FROM tags WHERE id = %s"
            affected = execute_modify(delete_query, [tag_id], conn)
            return affected > 0
        except Exception as e:
            print(f"删除标签失败: {str(e)}")
            conn.rollback()
            return False
        finally:
            conn.close()
