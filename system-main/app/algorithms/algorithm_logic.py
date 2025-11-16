#app/algorithms/algorithm_logic.py
import os
import shutil
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from db import get_db_connection, execute_query, execute_modify
from config import Config

class AlgorithmLogic:
    @staticmethod
    def get_algorithms(
            name: str = "",
            page: int = 1,
            page_size: int = 10,
            owner_type: str = "",
            owner_id: int = None,
            tag_id: str = ""
    ) -> Tuple[List[Dict], int]:
        """获取算法列表，支持分页和搜索"""
        where_clauses = []
        params = []

        if name:
            where_clauses.append("a.a_name LIKE %s")
            params.append(f"%{name}%")

        if owner_type:
            where_clauses.append("a.owner_type = %s")
            params.append(owner_type)

        if owner_id is not None:
            where_clauses.append("a.owner_id = %s")
            params.append(owner_id)

        # 标签筛选
        if tag_id:
            where_clauses.append("a.id IN (SELECT DISTINCT algorithm_id FROM algorithm_tags WHERE tag_id = %s)")
            params.append(tag_id)

        where_sql = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        offset = (page - 1) * page_size

        # 查询算法列表
        query = f"""
            SELECT a.*, 
                   (SELECT version_number FROM algorithms_version 
                    WHERE a_id = a.id ORDER BY create_time DESC LIMIT 1) as latest_version,
                   (SELECT update_time FROM algorithms_version 
                    WHERE a_id = a.id ORDER BY create_time DESC LIMIT 1) as version_update_time,
                   GROUP_CONCAT(DISTINCT t.id) as tag_ids
            FROM algorithms a
            LEFT JOIN algorithm_tags at ON a.id = at.algorithm_id
            LEFT JOIN tags t ON at.tag_id = t.id
            {where_sql}
            GROUP BY a.id
            ORDER BY a.update_time DESC, a.create_time DESC
            LIMIT %s OFFSET %s
        """
        params.extend([page_size, offset])
        algorithms = execute_query(query, params)

        # 检查 algorithms 是否为 None
        if algorithms is None:
            return [], 0

        # 查询总条数
        count_query = f"""
            SELECT COUNT(DISTINCT a.id) as total FROM algorithms a
            LEFT JOIN algorithm_tags at ON a.id = at.algorithm_id
            {where_sql}
        """
        count_result = execute_query(count_query, params[:len(params) - 2], fetchone=True)
        total = count_result['total'] if count_result else 0

        # 格式化结果
        result = []
        for alg in algorithms:
            # 处理标签
            tag_ids = []
            if alg.get('tag_ids'):
                tag_ids = [int(id) for id in alg['tag_ids'].split(',') if id]

            result.append({
                "id": alg["id"],
                "name": alg["a_name"],
                "description": alg["a_description"],
                "owner_type": alg["owner_type"],
                "owner_id": alg["owner_id"],
                "team": "个人" if alg["owner_type"] == "personal" else "团队",
                "tags": tag_ids,
                "created_at": alg["create_time"].isoformat() if alg["create_time"] else None,
                "updated_at": (alg["version_update_time"] or alg["update_time"]).isoformat()
                if (alg["version_update_time"] or alg["update_time"]) else None,
            })

        return result, total

    @staticmethod
    def get_algorithm_by_id(algorithm_id: int) -> Optional[Dict]:
        """根据ID获取算法详情"""
        query = """
            SELECT a.*,
                   GROUP_CONCAT(DISTINCT t.id) as tag_ids,
                   GROUP_CONCAT(DISTINCT t.name) as tag_names,
                   (SELECT JSON_ARRAYAGG(JSON_OBJECT(
                       'id', av.id,
                       'version_number', av.version_number,
                       'version_name', av.version_name,
                       'status', av.version_status,
                       'create_time', av.create_time
                   )) FROM algorithms_version av WHERE av.a_id = a.id) as versions
            FROM algorithms a
            LEFT JOIN algorithm_tags at ON a.id = at.algorithm_id
            LEFT JOIN tags t ON at.tag_id = t.id
            WHERE a.id = %s
            GROUP BY a.id
        """
        algorithm = execute_query(query, [algorithm_id], fetchone=True)

        if not algorithm:
            return None

        # 处理标签
        tag_ids = []
        if algorithm.get('tag_ids'):
            tag_ids = [int(id) for id in algorithm['tag_ids'].split(',') if id]

        # 格式化版本信息
        versions = []
        if algorithm["versions"]:
            try:
                import json
                versions = json.loads(algorithm["versions"])
            except:
                versions = []

        return {
            "id": algorithm["id"],
            "name": algorithm["a_name"],
            "description": algorithm["a_description"],
            "owner_type": algorithm["owner_type"],
            "owner_id": algorithm["owner_id"],
            "tags": tag_ids,
            "create_name": algorithm["create_name"],
            "create_by": algorithm["create_by"],
            "create_time": algorithm["create_time"].isoformat() if algorithm["create_time"] else None,
            "update_name": algorithm["update_name"],
            "update_by": algorithm["update_by"],
            "update_time": algorithm["update_time"].isoformat() if algorithm["update_time"] else None,
            "versions": versions
        }

    @staticmethod
    def create_algorithm(
            name: str,
            description: str,
            owner_type: str,
            owner_id: int,
            create_name: str,
            create_by: int,
            tags: List[int],
            script_content: str,
            version_name: str,
            version_description: str = ""
    ) -> Optional[int]:
        """创建新算法（同时创建初始版本）"""
        conn = get_db_connection()
        if not conn:
            return None

        try:
            # 1. 创建算法主记录
            alg_query = """
                INSERT INTO algorithms 
                (a_name, a_description, owner_type, owner_id, 
                 create_name, create_by, create_time)
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
            """
            alg_params = [
                name, description, owner_type, owner_id,
                create_name, create_by
            ]
            execute_modify(alg_query, alg_params, conn)

            # 获取新创建的算法ID
            alg_id = execute_query("SELECT LAST_INSERT_ID() as id", conn=conn, fetchone=True)["id"]

            # 2. 关联标签
            if tags and isinstance(tags, list):
                tag_values = ", ".join([f"({alg_id}, {tag_id})" for tag_id in tags])
                tag_query = f"""
                    INSERT INTO algorithm_tags (algorithm_id, tag_id)
                    VALUES {tag_values}
                """
                execute_modify(tag_query, conn=conn)

            # 3. 保存脚本文件
            save_dir = os.path.join(Config.ALGORITHM_SCRIPT_DIR, str(alg_id))
            os.makedirs(save_dir, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            file_name = f"alg_{alg_id}_v1.0_{timestamp}.py"
            file_path = os.path.join(save_dir, file_name)

            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(script_content)

            # 4. 创建初始版本
            version_query = """
                INSERT INTO algorithms_version
                (a_id, version_number, version_name, version_description,
                 version_status, version_script, script_text, create_name, create_by, create_time)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """
            version_params = [
                alg_id, "v1.0", version_name, version_description,
                "未发布", file_path, script_content, create_name, create_by
            ]
            execute_modify(version_query, version_params, conn)

            # 获取新创建的版本ID
            version_id = execute_query(
                "SELECT LAST_INSERT_ID() as id",
                conn=conn,
                fetchone=True
            )["id"]

            # 5. 为初始版本继承算法的标签
            if tags and isinstance(tags, list):
                tag_values = ", ".join([f"({version_id}, {tag_id})" for tag_id in tags])
                version_tag_query = f"""
                    INSERT INTO algorithm_version_tags (algorithm_version_id, tag_id)
                    VALUES {tag_values}
                """
                execute_modify(version_tag_query, conn=conn)

            return alg_id

        except Exception as e:
            print(f"创建算法失败: {str(e)}")
            conn.rollback()
            return None
        finally:
            conn.close()

    @staticmethod
    def add_algorithm_version(
            algorithm_id: int,
            version_number: str,
            version_name: str,
            version_description: str,
            file_path: str,
            create_name: str,
            create_by: int,
            tags: List[int],
            status: str = "未发布"
    ) -> Optional[int]:
        """为现有算法添加新版本"""
        # 检查算法是否存在
        alg_exists = execute_query(
            "SELECT id FROM algorithms WHERE id = %s",
            [algorithm_id],
            fetchone=True
        )
        if not alg_exists:
            return None

        # 检查版本号是否已存在
        version_exists = execute_query(
            "SELECT id FROM algorithms_version WHERE a_id = %s AND version_number = %s",
            [algorithm_id, version_number],
            fetchone=True
        )
        if version_exists:
            return None

        # 创建新版本
        conn = get_db_connection()
        try:
            version_query = """
                INSERT INTO algorithms_version
                (a_id, version_number, version_name, version_description,
                 version_status, version_script, create_name, create_by, create_time)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """
            version_params = [
                algorithm_id, version_number, version_name, version_description,
                status, file_path, create_name, create_by
            ]
            execute_modify(version_query, version_params, conn)
            version_id = execute_query("SELECT LAST_INSERT_ID() as id", conn=conn, fetchone=True)["id"]

            # 关联标签
            if tags and isinstance(tags, list):
                tag_values = ", ".join([f"({version_id}, {tag_id})" for tag_id in tags])
                tag_query = f"""
                    INSERT INTO algorithm_version_tags (algorithm_version_id, tag_id)
                    VALUES {tag_values}
                """
                execute_modify(tag_query, conn=conn)

            # 更新算法的更新时间
            execute_modify(
                "UPDATE algorithms SET update_by = %s, update_name = %s, update_time = NOW() WHERE id = %s",
                [create_by, create_name, algorithm_id],
                conn
            )
            return version_id
        except Exception as e:
            print(f"添加算法版本失败: {str(e)}")
            conn.rollback()
            return None
        finally:
            conn.close()

    @staticmethod
    def delete_algorithm(algorithm_id: int) -> bool:
        """删除算法（包括所有版本和文件）"""
        conn = get_db_connection()
        if not conn:
            return False

        try:
            # 1. 获取所有版本的文件路径
            versions = execute_query(
                "SELECT version_script FROM algorithms_version WHERE a_id = %s",
                [algorithm_id],
                conn=conn
            )

            # 2. 删除算法标签关联
            execute_modify(
                "DELETE FROM algorithm_tags WHERE algorithm_id = %s",
                [algorithm_id],
                conn
            )

            # 3. 删除版本标签关联
            execute_modify(
                "DELETE FROM algorithm_version_tags WHERE algorithm_version_id IN (SELECT id FROM algorithms_version WHERE a_id = %s)",
                [algorithm_id],
                conn
            )

            # 4. 删除版本记录
            execute_modify(
                "DELETE FROM algorithms_version WHERE a_id = %s",
                [algorithm_id],
                conn
            )

            # 5. 删除算法主记录
            affected = execute_modify(
                "DELETE FROM algorithms WHERE id = %s",
                [algorithm_id],
                conn
            )

            if affected:
                # 6. 删除本地文件和目录
                save_dir = os.path.join(Config.ALGORITHM_SCRIPT_DIR, str(algorithm_id))
                if os.path.exists(save_dir):
                    shutil.rmtree(save_dir, ignore_errors=True)
                return True
            return False

        except Exception as e:
            print(f"删除算法失败: {str(e)}")
            conn.rollback()
            return False
        finally:
            conn.close()

    @staticmethod
    def update_algorithm_status(
            algorithm_id: int,
            status: str,
            update_by: int,
            update_name: str
    ) -> bool:
        """更新算法状态"""
        query = """
            UPDATE algorithms 
            SET update_by = %s, update_name = %s, update_time = NOW()
            WHERE id = %s
        """
        params = [update_by, update_name, algorithm_id]
        affected = execute_modify(query, params)
        return affected > 0 if affected else False