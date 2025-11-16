from db import get_db_connection, execute_modify, execute_query
import pymysql
from datetime import datetime


# 获取模型列表
def get_models(name=None, page=1, page_size=10):
    query = """
    SELECT id, m_name AS name, m_description AS description, owner_type AS team, create_time, update_time
    FROM model
    """
    params = []
    if name:
        query += " WHERE m_name LIKE %s"
        params.append(f"%{name}%")
    query += " ORDER BY update_time DESC"
    query += " LIMIT %s OFFSET %s"
    params.extend([page_size, (page - 1) * page_size])

    results = execute_query(query, params)
    if results is None:
        return None, 0

    total_query = "SELECT COUNT(*) FROM model"
    if name:
        total_query += " WHERE m_name LIKE %s"
        total_params = [f"%{name}%"]
    else:
        total_params = []

    total = execute_query(total_query, total_params, fetchone=True)
    if total is None:
        return None, 0

    # 格式化结果，保持返回键名的兼容性
    formatted_results = []
    for item in results:
        # 统一team字段显示为中文
        team_display = "个人" if item["team"] in ["personal", "个人"] else "团队"
        formatted_results.append({
            "id": item["id"],
            "name": item["name"],
            "description": item["description"],
            "team": team_display,
            "created_at": item["create_time"].isoformat() if item["create_time"] else None,
            "updated_at": item["update_time"].isoformat() if item["update_time"] else None
        })

    return formatted_results, total['COUNT(*)']


# 创建模型
def create_model(name, description, owner_type, owner_id, model_file_path):
    conn = get_db_connection()
    if not conn:
        return None

    try:
        # 1. 创建模型主记录
        model_query = """
        INSERT INTO model (m_name, m_description, owner_type, owner_id, create_name, create_by, create_time, update_time)
        VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())
        """
        model_params = (
            name,
            description,
            owner_type,
            owner_id,
            'admin',  # 假设创建人是admin
            1  # 假设创建人ID是1
        )
        execute_modify(model_query, model_params, conn)

        # 获取新创建的模型ID
        model_id = execute_query("SELECT LAST_INSERT_ID() as id", conn=conn, fetchone=True)["id"]

        # 2. 创建初始版本（让触发器自动生成版本号）
        version_query = """
        INSERT INTO models_version
        (m_id, version_name, version_description, version_status, version_file_path, metrics, create_name, create_by, create_time)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
        """
        version_params = [
            model_id,
            f"{name}初始版本",  # 版本名称
            description or "初始版本",  # 版本描述
            "未发布",  # 版本状态
            model_file_path or "",  # 模型文件路径
            "{}",  # 默认指标为空JSON
            'admin',  # 创建人
            1  # 创建人ID
        ]
        execute_modify(version_query, version_params, conn)

        return model_id

    except Exception as e:
        print(f"创建模型失败: {str(e)}")
        conn.rollback()
        return None
    finally:
        conn.close()


# 删除模型
def delete_model(model_id):
    query = "DELETE FROM model WHERE id = %s"
    params = (model_id,)
    return execute_modify(query, params)


# 获取模型详情
def get_model(model_id):
    query = """
    SELECT id, m_name AS name, m_description AS description, owner_type AS team, create_time, update_time
    FROM model
    WHERE id = %s
    """
    params = (model_id,)
    result = execute_query(query, params, fetchone=True)

    # 格式化结果
    if result:
        # 统一team字段显示为中文
        team_display = "个人" if result["team"] in ["personal", "个人"] else "团队"
        return {
            "id": result["id"],
            "name": result["name"],
            "description": result["description"],
            "team": team_display,
            "created_at": result["create_time"].isoformat() if result["create_time"] else None,
            "updated_at": result["update_time"].isoformat() if result["update_time"] else None
        }
    return None


# 更新模型
def update_model(model_id, name, description, owner_type, owner_id):
    query = """
    UPDATE model
    SET m_name = %s, m_description = %s, owner_type = %s, owner_id = %s, update_time = %s
    WHERE id = %s
    """
    params = (
        name,
        description,
        owner_type,
        owner_id,
        datetime.now(),
        model_id
    )
    return execute_modify(query, params)
