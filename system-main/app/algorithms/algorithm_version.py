# app/algorithms/algorithm_version.py
import os
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from db import get_db_connection, execute_query, execute_modify
from app.algorithms.algorithm_logic import AlgorithmLogic
from config import Config



class AlgorithmVersionLogic:
    @staticmethod
    def get_algorithm_versions(
            algorithm_id: int,
            name: str = "",
            status: str = "",
            page: int = 1,
            page_size: int = 10
    ) -> Tuple[List[Dict], int]:
        """获取指定算法的所有版本列表"""
        where_clauses = ["av.a_id = %s"]
        params = [algorithm_id]

        if name:
            where_clauses.append("(av.version_name LIKE %s OR av.version_description LIKE %s)")
            params.extend([f"%{name}%", f"%{name}%"])

        if status:
            db_status = "已发布" if status == "published" else "未发布"
            where_clauses.append("av.version_status = %s")
            params.append(db_status)

        where_sql = "WHERE " + " AND ".join(where_clauses)
        offset = (page - 1) * page_size

        # 查询版本列表
        query = f"""
            SELECT av.*, 
                   av.create_name as createdby,
                   av.script_text as algorithm_script_content,
                   GROUP_CONCAT(t.id) as tag_ids,
                   GROUP_CONCAT(t.name) as tag_names
            FROM algorithms_version av
            LEFT JOIN algorithm_version_tags at ON av.id = at.algorithm_version_id
            LEFT JOIN tags t ON at.tag_id = t.id
            {where_sql}
            GROUP BY av.id
            ORDER BY av.create_time DESC
            LIMIT %s OFFSET %s
        """
        params.extend([page_size, offset])
        versions = execute_query(query, params)

        # 查询总条数
        count_query = f"""
            SELECT COUNT(*) as total FROM algorithms_version av
            {where_sql}
        """
        count_result = execute_query(count_query, params[:len(params) - 2], fetchone=True)
        total = count_result['total'] if count_result else 0

        # 格式化结果
        result = []
        for version in versions:
            tag_ids = []
            if version.get('tag_ids'):
                tag_ids = [int(id) for id in version['tag_ids'].split(',') if id]

            result.append({
                "version_id": version["id"],
                "version_number": version["version_number"],
                "version_name": version["version_name"],
                "description": version["version_description"],
                "status": "published" if version["version_status"] == "已发布" else "unpublished",
                "tags": tag_ids,
                "createdby": version["createdby"] or "未知用户",
                "generation_time": version["create_time"].isoformat() if version["create_time"] else None,
                "algorithm_script": version["algorithm_script_content"] or ""
            })

        return result, total

    @staticmethod
    def get_version_by_id(algorithm_id: int, version_id: int) -> Optional[Dict]:
        """获取指定算法的特定版本详情"""
        query = """
            SELECT av.*, 
                   a.a_name as algorithm_name,
                   av.create_name as createdby,
                   GROUP_CONCAT(t.id) as tag_ids,
                   GROUP_CONCAT(t.name) as tag_names,
                   prev.version_number as inherited_from_version_number,
                   prev.version_name as inherited_from_version_name
            FROM algorithms_version av
            LEFT JOIN algorithms a ON av.a_id = a.id
            LEFT JOIN algorithm_version_tags at ON av.id = at.algorithm_version_id
            LEFT JOIN tags t ON at.tag_id = t.id
            LEFT JOIN algorithms_version prev ON av.inherited_from = prev.id
            WHERE av.a_id = %s AND av.id = %s
            GROUP BY av.id
        """
        version = execute_query(query, [algorithm_id, version_id], fetchone=True)

        if not version:
            return None

        # 处理标签数据
        tag_ids = []
        if version.get('tag_ids'):
            tag_ids = [int(id) for id in version['tag_ids'].split(',') if id]

        # 读取脚本内容 - 优先使用数据库中的script_text字段
        script_content = version.get("script_text") or ""
        
        # 如果数据库中没有脚本内容，则从文件读取（兼容旧数据）
        if not script_content:
            script_path = version["version_script"]
            if os.path.exists(script_path):
                try:
                    with open(script_path, 'r', encoding='utf-8') as f:
                        script_content = f.read()
                except Exception as e:
                    print(f"读取脚本文件失败: {str(e)}")

        return {
            "version_id": version["id"],
            "version_name": version["version_name"],
            "description": version["version_description"],
            "status": "published" if version["version_status"] == "已发布" else "unpublished",
            "tags": tag_ids,
            "algorithm_name": version["algorithm_name"],
            "createdby": version["createdby"] or "未知用户",
            "generation_time": version["create_time"].isoformat() if version["create_time"] else None,
            "algorithm_script": script_content,
            "inherited_from": version["inherited_from"] or "无",
            "inherited_from_version_number": version.get("inherited_from_version_number") or None,
            "inherited_from_version_name": version.get("inherited_from_version_name") or None,
            "category_name": version.get("category_name") or "未分类"
        }

    @staticmethod
    def create_version(
            algorithm_id: int,
            version_name: str,
            description: str,
            tags: List[int],
            script_content: str,
            create_by: int,
            create_name: str,
            inherited_from: int = None
    ) -> Optional[Dict]:
        """创建新的算法版本"""
        # 检查算法是否存在
        algorithm = AlgorithmLogic.get_algorithm_by_id(algorithm_id)
        if not algorithm:
            return None

        # 版本号将由数据库触发器自动生成，这里不需要手动生成
        # 触发器会自动生成 V1.0, V2.0, V3.0... 格式的版本号

        # 保存脚本内容到文件
        save_dir = os.path.join(Config.ALGORITHM_SCRIPT_DIR, str(algorithm_id))
        os.makedirs(save_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        # 文件名使用临时版本号，实际版本号由触发器生成
        file_name = f"version_temp_{timestamp}.py"
        file_path = os.path.join(save_dir, file_name)

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
        except Exception as e:
            print(f"保存脚本文件失败: {str(e)}")
            return None

        # 数据库事务
        conn = get_db_connection()
        if not conn:
            return None

        try:
            # 1. 创建版本记录（不指定version_number，让触发器自动生成）
            version_query = """
                INSERT INTO algorithms_version
                (a_id, version_name, version_description,
                 version_status, version_script, script_text, create_name, create_by, 
                 create_time, inherited_from)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW(), %s)
            """
            version_params = [
                algorithm_id, version_name, description,
                "未发布", file_path, script_content, create_name, create_by, inherited_from
            ]
            execute_modify(version_query, version_params, conn)

            # 获取新创建的版本ID和触发器生成的版本号
            version_info = execute_query(
                "SELECT LAST_INSERT_ID() as id",
                conn=conn,
                fetchone=True
            )
            version_id = version_info["id"]
            
            # 获取触发器生成的版本号
            version_data = execute_query(
                "SELECT version_number FROM algorithms_version WHERE id = %s",
                [version_id],
                conn=conn,
                fetchone=True
            )
            generated_version_number = version_data["version_number"] if version_data else "V1.0"

            # 2. 关联标签
            if tags and isinstance(tags, list):
                tag_values = ", ".join([f"({version_id}, {tag_id})" for tag_id in tags])
                tag_query = f"""
                    INSERT INTO algorithm_version_tags (algorithm_version_id, tag_id)
                    VALUES {tag_values}
                """
                execute_modify(tag_query, conn=conn)

            # 3. 更新算法的更新时间
            execute_modify(
                """
                UPDATE algorithms 
                SET update_by = %s, update_name = %s, update_time = NOW() 
                WHERE id = %s
                """,
                [create_by, create_name, algorithm_id],
                conn
            )

            # 返回新创建的版本信息
            return {
                "version_id": version_id,
                "version_name": version_name,
                "version_number": generated_version_number,  # 使用触发器生成的版本号
                "description": description,
                "status": "unpublished",
                "tags": tags,
                "createdby": create_name,
                "generation_time": datetime.now().isoformat(),
                "algorithm_script": script_content
            }

        except Exception as e:
            print(f"创建版本失败: {str(e)}")
            conn.rollback()
            if os.path.exists(file_path):
                os.remove(file_path)
            return None
        finally:
            conn.close()

    @staticmethod
    def update_version_status(
            version_id: int,
            new_status: str,
            update_by: int,
            update_name: str
    ) -> bool:
        """更新算法版本状态"""
        db_status = "已发布" if new_status == "published" else "未发布"

        query = """
            UPDATE algorithms_version 
            SET version_status = %s,
                update_by = %s,
                update_name = %s,
                update_time = NOW()
            WHERE id = %s
        """
        params = [db_status, update_by, update_name, version_id]
        affected = execute_modify(query, params)
        return affected > 0 if affected else False

    @staticmethod
    def get_version_tags(version_id: int) -> List[Dict]:
        """获取指定版本的标签"""
        query = """
            SELECT t.id, t.name 
            FROM tags t
            JOIN algorithm_version_tags at ON t.id = at.tag_id
            WHERE at.algorithm_version_id = %s
        """
        tags = execute_query(query, [version_id])
        return tags if tags else []

    @staticmethod
    def get_all_tags() -> List[Dict]:
        """获取所有可用标签"""
        query = "SELECT id, name FROM tags ORDER BY name"
        tags = execute_query(query)
        return tags if tags else []

    @staticmethod
    def download_script(version_id: int) -> Optional[str]:
        """获取指定版本的脚本内容"""
        query = """
            SELECT version_script FROM algorithms_version
            WHERE id = %s
        """
        version = execute_query(query, [version_id], fetchone=True)

        if not version or not version["version_script"]:
            return None

        script_path = version["version_script"]
        if os.path.exists(script_path):
            try:
                with open(script_path, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                print(f"读取脚本文件失败: {str(e)}")

        return None

    @staticmethod
    def delete_version(algorithm_id: int, version_id: int) -> bool:
        """删除指定版本"""
        conn = get_db_connection()
        if not conn:
            return False

        try:
            # 1. 获取版本文件路径
            version = execute_query(
                "SELECT version_script FROM algorithms_version WHERE id = %s AND a_id = %s",
                [version_id, algorithm_id],
                conn=conn,
                fetchone=True
            )
            if not version:
                return False

            # 2. 删除标签关联
            execute_modify(
                "DELETE FROM algorithm_version_tags WHERE algorithm_version_id = %s",
                [version_id],
                conn
            )

            # 3. 删除版本记录
            affected = execute_modify(
                "DELETE FROM algorithms_version WHERE id = %s AND a_id = %s",
                [version_id, algorithm_id],
                conn
            )

            if affected:
                # 4. 删除版本文件
                if os.path.exists(version["version_script"]):
                    os.remove(version["version_script"])
                return True
            return False

        except Exception as e:
            print(f"删除版本失败: {str(e)}")
            conn.rollback()
            return False
        finally:
            conn.close()