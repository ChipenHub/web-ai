from db import execute_query, execute_modify, get_db_connection
from flask import current_app
import os
import re

TABLE = "method_version"

def _fmt(rows):
    """统一格式化时间"""
    for r in rows:
        if r.get('create_time'):
            r['create_time'] = r['create_time'].strftime('%Y-%m-%d %H:%M:%S')
        if r.get('update_time'):
            r['update_time'] = r['update_time'].strftime('%Y-%m-%d %H:%M:%S')
    return rows

def get_page(method_id, name="", status="", page=1, size=10):
    where = f"WHERE method_id={int(method_id)} AND mv_status!='已销毁'"
    if name:
        where += f" AND mv_name LIKE '%{name}%'"
    if status:
        where += f" AND mv_status='{status}'"
    total = execute_query(f"SELECT COUNT(*) c FROM {TABLE} {where}")[0]["c"]
    offset = (page - 1) * size
    rows = execute_query(
        f"SELECT * FROM {TABLE} {where} ORDER BY id DESC LIMIT {offset},{size}"
    )
    _fmt(rows)                 # <-- 格式化
    return {"total": total, "records": rows}

def get_detail(_id):
    row = execute_query(
        f"SELECT * FROM {TABLE} WHERE id=%s",
        (_id,),
        fetchone=True
    )
    if not row:
        return None

    _fmt([row])
    # 这里继续调用也没问题，因为 get_version_script_content 已独立
    row['scriptContent'] = get_version_script_content(_id)
    return row

def toggle_publish(_id, publish: bool):
    status = "已发布" if publish else "未发布"
    return execute_modify(
        f"UPDATE {TABLE} SET mv_status=%s WHERE id=%s",
        (status, _id)
    )

def safe(name: str) -> str:
    return re.sub(r'[^\w\-_]', '_', name)

def build_relative_path(method_id: int, create_by: int,
                        method_name: str, version_name: str) -> str:
    """
    生成相对路径：method/{create_by}/{safe(method_name)}/{safe(version_name)}.py
    """
    return os.path.join("method", str(create_by),
                        safe(method_name), f"{safe(version_name)}.py")

def create_version(data: dict):
    """
    创建新版本
    :param data: 字段均已就绪（mv_info、mv_params 已是 json 字符串）
    :return: 新主键 id 或 None
    """
    script_content = data.pop("scriptContent", None)
    if script_content is None:
        print("【create_version】scriptContent 为空")
        return None

    method_id = data["method_id"]
    create_by = data["create_by"]
    mv_name   = data["mv_name"]

    # 2. 取方法名
    method_row = execute_query(
        "SELECT m_name FROM method WHERE id = %s",
        (method_id,), fetchone=True
    )
    if not method_row:
        print("【create_version】method 不存在")
        return None
    method_name = method_row["m_name"]

    # 3. 拼相对路径：..\..\method\{create_by}\{method_name}\{mv_name}.py
    rel_path = os.path.join('..', '..', 'method',
                            str(create_by), method_name, f"{mv_name}.py")

    # 4. 绝对路径
    abs_path = os.path.join(os.path.dirname(__file__), rel_path)

    # 5. 写文件
    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
    with open(abs_path, 'w', encoding='utf-8') as f:
        f.write(script_content)

    # 6. 入库字段（mv_info、mv_params 已是字符串，不再 dumps）
    data["mv_file_path"] = rel_path.replace('/', '\\')   # 保持反斜杠

    # 7. 入库
    conn = get_db_connection()
    if conn is None:
        return None
    try:
        with conn.cursor() as cur:
            sql = f"""
            INSERT INTO {TABLE} (
                method_id, mv_info, mv_name, mv_description,
                mv_file_path, mv_params, create_by, create_name
            ) VALUES (
                %(method_id)s, %(mv_info)s, %(mv_name)s, %(mv_description)s,
                %(mv_file_path)s, %(mv_params)s, %(create_by)s, %(create_name)s
            )
            """
            cur.execute(sql, data)
            conn.commit()
            return cur.lastrowid
    except Exception as e:
        conn.rollback()
        # 清理已写文件
        if os.path.exists(abs_path):
            os.remove(abs_path)
        print("【create_version 异常】", e)
        return None
    finally:
        conn.close()

# 查当前方法下全部版本（仅给下拉框用）
def get_all_versions(method_id: int):
    return execute_query(
        f"SELECT id,mv_number,mv_name FROM {TABLE} "
        "WHERE method_id=%s AND mv_status!='已销毁' "
        "ORDER BY id DESC",
        (method_id,)
    )

def get_version_script_content(version_id: int) -> str:
    """
    根据版本主键读取脚本文件内容
    """
    row = execute_query(
        f"SELECT mv_file_path FROM {TABLE} WHERE id=%s",
        (version_id,),
        fetchone=True
    )
    if not row or not row.get("mv_file_path"):
        raise ValueError("版本不存在或未上传脚本")

    base_dir = current_app.config.get('SCRIPT_STORAGE_ROOT', 'storage/scripts')
    full_path = os.path.join(base_dir, row["mv_file_path"])

    if not os.path.exists(full_path):
        raise ValueError("脚本文件不存在")

    with open(full_path, 'r', encoding='utf-8') as f:
        return f.read()

def get_file_stream(abs_path: str):
    """
    把文件读成二进制流，供 send_file 使用
    如果以后需要做 MinIO/OSS，可在这里替换实现
    """
    if not os.path.isfile(abs_path):
        raise FileNotFoundError
    return abs_path