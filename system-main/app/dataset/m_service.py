from db import execute_query, get_db_connection
import os
import re
import json

UPLOAD_ROOT = os.path.join(os.path.dirname(__file__), '..', '..', 'method')

def _safe(s: str) -> str:
    """仅保留中英文字母、数字、下划线，其余替换为 _"""
    return re.sub(r'[^a-zA-Z0-9_\u4e00-\u9fa5]', '_', s)


# ------------------------------------------------------------------
# 1. 分页
# ------------------------------------------------------------------
def get_method_page(name=None, page=1, size=10):
    where, params = [], []
    if name:
        where.append("m_name LIKE %s")
        params.append(f"%{name}%")

    sql_cnt = f"SELECT COUNT(*) AS c FROM method{' WHERE ' + ' AND '.join(where) if where else ''}"
    total = execute_query(sql_cnt, params, fetchone=True)['c']

    offset = (page - 1) * size
    sql = f"""
        SELECT id, m_name, m_description, owner_type, owner_id,
               create_name, create_by, create_time
        FROM method
        {('WHERE ' + ' AND '.join(where)) if where else ''}
        ORDER BY id DESC
        LIMIT %s OFFSET %s
    """
    params.extend([size, offset])
    rows = execute_query(sql, params)

    for r in rows:
        r['create_time'] = r['create_time'].strftime('%Y-%m-%d %H:%M:%S')
    return {'total': total, 'records': rows}


# ------------------------------------------------------------------
# 2. 新增方法 + 版本（事务）
#    文件路径：method/{create_by}/{safe(m_name)}/{safe(mv_name)}.py
# ------------------------------------------------------------------
def add_method_with_version(m_name, m_description, owner_type, owner_id,
                            mv_name, mv_description, file,
                            mv_params=None, create_by=1, create_name='颜暮凌'):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            # 1. 插入method表
            sql_m = """
                INSERT INTO method (m_name, m_description, owner_type, owner_id, create_by, create_name)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            cur.execute(sql_m, [m_name, m_description, owner_type, owner_id, create_by, create_name])
            method_id = cur.lastrowid

            # 2. 构造文件路径并保存文件
            safe_method = _safe(m_name)
            safe_version = _safe(mv_name)

            # 构建绝对路径用于实际文件操作
            target_abs_dir = os.path.join(UPLOAD_ROOT, str(create_by), safe_method)
            os.makedirs(target_abs_dir, exist_ok=True)
            target_abs_path = os.path.join(target_abs_dir, f"{safe_version}.py")

            # 保存文件到绝对路径
            file.save(target_abs_path)

            # 计算相对路径（相对于当前脚本文件所在目录）
            current_file_dir = os.path.dirname(__file__)  # 当前脚本所在目录
            target_rel_path = os.path.relpath(target_abs_path, current_file_dir)
            # 将路径中的正斜杠统一转换为反斜杠（符合Windows路径格式）
            target_rel_path = target_rel_path.replace('/', '\\')

            # 3. 插入method_version表（存储相对路径）
            sql_v = """
                INSERT INTO method_version
                (method_id, mv_info, mv_name, mv_description, mv_status, mv_file_path, mv_params, create_by, create_name)
                VALUES (%s, '[]', %s, %s, '未发布', %s, %s, %s, %s)
            """
            cur.execute(sql_v, [
                method_id,
                mv_name,
                mv_description,
                target_rel_path,  # 存储相对路径
                json.dumps(mv_params) if mv_params else '{}',
                create_by,
                create_name
            ])
            version_id = cur.lastrowid

        conn.commit()
        return {'methodId': method_id, 'versionId': version_id}
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def list_method_tree():
    """
    构造方法树：
    [
      {
        id: "m1",
        label: "StandardClean",
        children: [
          {
            id: "mv6",
            label: "V2.0",
            leaf: True,
            mvFilePath: "/fs/mv6.py",
            mvParams: { ... }
          }
        ]
      }
    ]
    """
    methods = execute_query("SELECT id, m_name FROM method")
    tree = []
    for m in methods:
        vers = execute_query(
            "SELECT id, mv_number, mv_name, mv_file_path, mv_params "
            "FROM method_version WHERE method_id=%s",
            (m["id"],)
        )
        children = []
        for v in vers:
            children.append({
                "id": v['id'],
                "label": v["mv_name"],
                "leaf": True,
                "mvFilePath": v["mv_file_path"],
                "mvParams": json.loads(v["mv_params"]) if v["mv_params"] else {}
            })
        tree.append({
            "id": f"m{m['id']}",
            "label": m["m_name"],
            "children": children
        })
    return tree