import os
import json
from db import execute_query, execute_modify, get_db_connection
import logging
logger = logging.getLogger(__name__)

# 项目上传根目录，按需调整
UPLOAD_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'dataset'))
# 标准化路径，处理不同系统的路径分隔符问题
UPLOAD_ROOT = os.path.normpath(UPLOAD_ROOT)
logger.info(f"UPLOAD_ROOT 绝对路径: {UPLOAD_ROOT}")

# -------------------- 查询分页 --------------------
def get_version_page(dataset_id, current=1, size=10, dv_name=None, dv_status=None):
    """
    分页 + 筛选版本列表
    :return: {"total": int, "records": [dict, ...]}
    """
    where, params = ["dataset_id = %s"], [dataset_id]
    if dv_name:
        where.append("dv_name LIKE %s")
        params.append(f"%{dv_name}%")
    if dv_status:
        where.append("dv_status = %s")
        params.append(dv_status)

    # 总数
    sql_count = f"SELECT COUNT(*) AS c FROM dataset_version WHERE {' AND '.join(where)}"
    total = execute_query(sql_count, params, fetchone=True)["c"]

    # 分页数据
    offset = (current - 1) * size
    sql_records = f"""
        SELECT id, dataset_id, dv_number, dv_name, dv_description, dv_status,
               create_name, create_by, create_time
        FROM dataset_version
        WHERE {' AND '.join(where)}
        ORDER BY id DESC
        LIMIT %s OFFSET %s
    """
    params.extend([size, offset])
    records = execute_query(sql_records, params)

    # datetime 转字符串
    for row in records:
        row["create_time"] = row["create_time"].strftime("%Y-%m-%d %H:%M:%S")
    return {"total": total, "records": records}


# -------------------- 新增版本 --------------------
def add_version(dataset_id, dv_name, dv_description, create_by, create_name):
    """
    新增一条版本记录，状态默认“未发布”
    """
    sql = """
        INSERT INTO dataset_version
        (dataset_id, dv_number, dv_name, dv_description, dv_status,
         dv_infos, pv_id, dv_file_path, create_by, create_name)
        VALUES (%s, %s, %s, %s, '未发布', '[]', 0, '', %s, %s)
    """
    execute_modify(sql, [dataset_id, dv_name, dv_description, create_by, create_name])


# -------------------- 发布 / 取消发布 --------------------
def toggle_publish(id, status):
    """
    status: '已发布' 或 '未发布'
    """
    execute_modify("UPDATE dataset_version SET dv_status = %s WHERE id = %s", [status, id])


# -------------------- 批量销毁 --------------------
# def destroy(ids):
#     """
#     ids: List[int]
#     """
#     placeholder = ",".join(["%s"] * len(ids))
#     sql = f"UPDATE dataset_version SET dv_status = '已销毁' WHERE id IN ({placeholder})"
#     execute_modify(sql, ids)

def get_valid_file_path(rel_path):
    """确保文件路径在UPLOAD_ROOT范围内并返回绝对路径"""
    if not rel_path or not rel_path.strip():
        logger.warning("相对路径为空")
        return None

    # 计算绝对路径
    abs_path = os.path.normpath(os.path.join(UPLOAD_ROOT, rel_path))
    logger.debug(f"根据相对路径计算的绝对路径: {abs_path}")

    # 安全检查
    upload_root_abs = os.path.abspath(UPLOAD_ROOT)
    file_abs = os.path.abspath(abs_path)

    # 增加详细的路径对比信息
    logger.debug(f"UPLOAD_ROOT: {upload_root_abs}")
    logger.debug(f"文件路径: {file_abs}")
    logger.debug(f"路径是否匹配: {file_abs.startswith(upload_root_abs)}")
    logger.debug(f"路径差异部分: {file_abs[len(upload_root_abs):] if file_abs.startswith(upload_root_abs) else '完全不匹配'}")

    if not file_abs.startswith(upload_root_abs):
        logger.warning(f"路径安全检查失败 - 文件不在UPLOAD_ROOT范围内")
        logger.warning(f"预期根目录: {upload_root_abs}")
        logger.warning(f"实际文件路径: {file_abs}")
        return None

    return abs_path

def destroy(ids):
    if not ids:
        return

    conn = get_db_connection()
    try:
        conn.begin()

        placeholder = ",".join(["%s"] * len(ids))
        # 1. 先查询待销毁版本的信息（需获取对应的 dataset_id，用于后续主表状态判断）
        rows = execute_query(
            f"SELECT id, dv_file_path, dataset_id FROM dataset_version WHERE id IN ({placeholder})",
            ids,
            conn=conn
        )
        logger.info(f"准备销毁 {len(rows)} 个版本，共 {len(rows)} 个文件路径需要删除")

        # 收集当前销毁操作涉及的所有数据集ID（去重，避免重复查询）
        related_dataset_ids = list({row["dataset_id"] for row in rows})
        logger.info(f"当前销毁操作涉及的数据集ID: {related_dataset_ids}")

        # 2. 逐个删除文件
        for r in rows:
            version_id = r["id"]
            rel_path = r["dv_file_path"]
            logger.info(f"处理版本 {version_id}，数据库存储的相对路径: {rel_path}")

            # 转换为绝对路径
            current_file_dir = os.path.dirname(__file__)
            abs_path = os.path.abspath(os.path.join(current_file_dir, rel_path))
            logger.info(f"转换后的绝对路径: {abs_path}")

            # 验证路径是否在UPLOAD_ROOT下
            if not os.path.commonprefix([abs_path, UPLOAD_ROOT]) == UPLOAD_ROOT:
                logger.warning(f"路径安全检查失败，跳过删除: {abs_path}")
                continue

            # 尝试删除文件
            try:
                if os.path.isfile(abs_path):
                    os.remove(abs_path)
                    logger.info(f"成功删除文件: {abs_path}")

                    # 尝试删除空文件夹
                    dir_path = os.path.dirname(abs_path)
                    if os.path.isdir(dir_path) and not os.listdir(dir_path):
                        os.rmdir(dir_path)
                        logger.info(f"成功删除空文件夹: {dir_path}")
                else:
                    logger.warning(f"路径不是文件或不存在: {abs_path}")
            except Exception as e:
                logger.error(f"删除文件失败: {abs_path}, 错误: {e}", exc_info=True)

        # 3. 批量更新版本状态为“已销毁”
        execute_modify(
            f"UPDATE dataset_version SET dv_status='已销毁' WHERE id IN ({placeholder})",
            ids,
            conn=conn
        )

        # 4. 核心新增逻辑：检查每个关联数据集的版本是否全部已销毁，同步主表状态
        for dataset_id in related_dataset_ids:
            # 查询该数据集下是否存在“未销毁”的版本
            remaining_version = execute_query(
                """
                SELECT COUNT(*) AS remaining 
                FROM dataset_version 
                WHERE dataset_id = %s AND dv_status != '已销毁'
                """,
                [dataset_id],
                fetchone=True,
                conn=conn
            )["remaining"]

            if remaining_version == 0:
                # 无未销毁版本，将主表状态改为“已销毁”
                execute_modify(
                    "UPDATE dataset SET d_status = '已销毁' WHERE id = %s",
                    [dataset_id],
                    conn=conn
                )
                logger.info(f"数据集 {dataset_id} 下所有版本已销毁，主表状态更新为'已销毁'")
            else:
                logger.info(f"数据集 {dataset_id} 下仍有 {remaining_version} 个未销毁版本，主表状态保持不变")

        conn.commit()
        logger.info(f"版本销毁成功，ids={ids}")
    except Exception as e:
        conn.rollback()
        logger.error(f"销毁版本时发生错误: {e}", exc_info=True)
        raise
    finally:
        conn.close()


# -------------------- 查看详情 --------------------
def get_version_detail(id):
    """
    返回单条记录（字典），datetime 已转字符串，包含关联的processed_version表字段
    """
    # 使用LEFT JOIN连接两个表，确保即使没有关联的处理版本也能返回基础数据
    query = """
    SELECT dv.*, pv.pv_name, pv.pv_yaml_file, pv.pv_result
    FROM dataset_version dv
    LEFT JOIN processed_version pv ON dv.pv_id = pv.id
    WHERE dv.id = %s
    """
    row = execute_query(query, [id], fetchone=True)
    if not row:
        return None

    # 时间格式化
    row["create_time"] = row["create_time"].strftime("%Y-%m-%d %H:%M:%S")
    if row.get("update_time"):
        row["update_time"] = row["update_time"].strftime("%Y-%m-%d %H:%M:%S")

    # JSON 字段反序列化（dv_infos）
    if row.get("dv_infos"):
        row["dv_infos"] = json.loads(row["dv_infos"]) if isinstance(row["dv_infos"], str) else row["dv_infos"]

    # processed_version表的字段会自动包含在结果中
    # 包括pv_name和pv_yaml_file

    return row


def list_undestroy_tree():
    """
    返回未销毁的数据集及其未销毁版本（树形），版本节点包含文件后缀
    """
    # 1. 查询所有未销毁的数据集（主节点）
    datasets = execute_query(
        "SELECT id, d_name FROM dataset WHERE d_status!='已销毁' ORDER BY id DESC"
    )

    # 2. 为每个数据集查询其未销毁的版本，并截取文件后缀
    for ds in datasets:
        # 新增查询 dv_file_path 字段，用于截取文件后缀
        versions = execute_query(
            "SELECT id dv_id, dv_name, dv_file_path "
            "FROM dataset_version "
            "WHERE dataset_id=%s AND dv_status!='已销毁' "
            "ORDER BY id DESC",
            (ds["id"],)
        )

        # 处理每个版本：截取文件后缀，拼接版本名称（或单独返回后缀字段）
        ds["children"] = []
        for v in versions:
            # 从 dv_file_path 中截取文件后缀（如 ".csv"、".xls"）
            # os.path.splitext 可处理任意路径格式，直接返回 (文件名, 后缀) 元组
            _, file_suffix = os.path.splitext(v["dv_file_path"])

            version_node = {
                "id": v["dv_id"],
                "name": v["dv_name"],
                "file_suffix": file_suffix  # 前端可自行决定是否显示
            }

            ds["children"].append(version_node)

    return datasets