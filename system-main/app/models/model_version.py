# app/models/model_version.py
from db import get_db_connection, execute_modify, execute_query
import pymysql
from datetime import datetime

# 获取模型版本详情
def get_model_version(model_id, version_id):
    query = """
    SELECT 
        mv.id, 
        mv.version_number, 
        mv.version_name, 
        mv.version_description, 
        mv.version_status, 
        mv.version_file_path, 
        mv.create_name, 
        mv.create_time, 
        mv.update_time,
        m.m_name AS model_name,
        m.m_description AS model_description,
        m.owner_type AS team,
        m.owner_id AS owner_id
    FROM 
        models_version mv
    LEFT JOIN 
        model m ON mv.m_id = m.id
    WHERE 
        mv.m_id = %s AND mv.id = %s
    """
    params = (model_id, version_id)
    result = execute_query(query, params, fetchone=True)
    if result and result['version_file_path']:
        result['version_file_path'] = result['version_file_path'].split('/')[-5:]  # 只显示后五层路径
    return result

# 下载模型文件
def download_model_file(version_id):
    query = """
    SELECT version_file_path
    FROM models_version
    WHERE id = %s
    """
    params = (version_id,)
    result = execute_query(query, params, fetchone=True)
    return result['version_file_path'] if result else None

# 获取模型版本列表
def get_model_versions(model_id, name=None, status=None, page=1, page_size=10):
    query = """
    SELECT 
        id, 
        version_number, 
        version_name, 
        version_description AS description, 
        version_status AS status, 
        version_file_path, 
        create_name AS created_by, 
        create_time AS created_at, 
        update_time AS updated_at
    FROM models_version
    WHERE m_id = %s
    """
    params = [model_id]
    if name:
        query += " AND version_name LIKE %s"
        params.append(f"%{name}%")
    if status:
        query += " AND version_status = %s"
        params.append(status)
    query += " ORDER BY update_time DESC"
    query += " LIMIT %s OFFSET %s"
    params.extend([page_size, (page - 1) * page_size])

    results = execute_query(query, params)
    if results is None:
        return None, 0

    total_query = "SELECT COUNT(*) FROM models_version WHERE m_id = %s"
    total_params = [model_id]
    if name:
        total_query += " AND version_name LIKE %s"
        total_params.append(f"%{name}%")
    if status:
        total_query += " AND version_status = %s"
        total_params.append(status)

    total = execute_query(total_query, total_params, fetchone=True)
    if total is None:
        return None, 0

    # 格式化结果，确保时间字段格式正确，状态字段映射正确
    formatted_results = []
    for item in results:
        formatted_item = dict(item)
        # 格式化时间字段
        if formatted_item.get('created_at'):
            formatted_item['created_at'] = formatted_item['created_at'].isoformat()
        if formatted_item.get('updated_at'):
            formatted_item['updated_at'] = formatted_item['updated_at'].isoformat()
        
        # 状态字段映射：数据库中的中文状态映射为前端期望的英文状态
        status_mapping = {
            '已发布': 'published',
            '未发布': 'unpublished'
        }
        if formatted_item.get('status') in status_mapping:
            formatted_item['status'] = status_mapping[formatted_item['status']]
        
        formatted_results.append(formatted_item)

    return formatted_results, total['COUNT(*)']

# 创建模型版本
def create_model_version(model_id, version_name, version_description, version_file_path, tags):
    query = """
    INSERT INTO models_version (m_id, version_number, version_name, version_description, version_status, version_file_path, create_name, create_by, create_time, update_time)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        model_id,
        '1.0',  # 默认版本号
        version_name,
        version_description,
        '未发布',
        version_file_path,
        'admin',  # 假设创建人是admin
        1,  # 假设创建人ID是1
        datetime.now(),
        datetime.now()
    )
    version_id = execute_modify(query, params)
    if version_id is None:
        return None

    for tag_id in tags:
        tag_query = """
        INSERT INTO model_version_tags (version_id, tag_id)
        VALUES (%s, %s)
        """
        tag_params = (version_id, tag_id)
        execute_modify(tag_query, tag_params)

    return version_id

# 更新模型版本状态
def update_model_version_status(version_id, status):
    query = """
    UPDATE models_version
    SET version_status = %s, update_time = %s
    WHERE id = %s
    """
    params = (status, datetime.now(), version_id)
    return execute_modify(query, params)