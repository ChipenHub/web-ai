from db import execute_query, execute_modify, get_db_connection
import json

TABLE = "processed"

def fmt_time(rows):
    for r in rows:
        if r.get("create_time"):
            r["create_time"] = r["create_time"].strftime("%Y-%m-%d %H:%M:%S")
        if r.get("update_time"):
            r["update_time"] = r["update_time"].strftime("%Y-%m-%d %H:%M:%S")
    return rows

def get_page(name: str = "", page: int = 1, size: int = 10):
    where = "WHERE 1=1"
    if name:
        where += f" AND p_name LIKE '%{name}%'"
    total = execute_query(f"SELECT COUNT(*) c FROM {TABLE} {where}")[0]["c"]
    offset = (page - 1) * size
    rows = execute_query(
        f"SELECT * FROM {TABLE} {where} ORDER BY id DESC LIMIT {offset},{size}"
    )
    fmt_time(rows)
    # 把 dv_infos 反序列化
    for r in rows:
        r["dv_infos"] = json.loads(r["dv_infos"]) if r["dv_infos"] else []
    return {"total": total, "records": rows}

def createData(data: dict):
    conn = get_db_connection()
    if conn is None:
        return None
    try:
        with conn.cursor() as cur:
            sql = f"""
            INSERT INTO {TABLE} (dv_infos,p_name,p_description,create_by,create_name)
            VALUES (%(dv_infos)s,%(p_name)s,%(p_description)s,%(create_by)s,%(create_name)s)
            """
            cur.execute(sql, data)
            conn.commit()
            return cur.lastrowid
    except Exception as e:
        conn.rollback()
        print("create error:", e)
        return None
    finally:
        conn.close()

def get_processed_by_id(pid: int):
    """
    根据主键查询 processed 记录，并把 dv_infos 反序列化
    """
    sql = "SELECT * FROM processed WHERE id=%s LIMIT 1"
    rows = execute_query(sql, (pid,))
    if not rows:
        raise ValueError("记录不存在")
    row = rows[0]
    row["dv_infos"] = json.loads(row["dv_infos"]) if row["dv_infos"] else []
    return row