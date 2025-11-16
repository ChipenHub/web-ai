import os
import shutil
import logging
from db import get_db_connection, execute_modify, execute_query

# 配置日志 - 设置为CRITICAL级别以关闭大部分日志输出
# 如需启用日志，可改为logging.INFO
logging.basicConfig(level=logging.CRITICAL)
# logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 定义上传根目录的绝对路径
UPLOAD_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'dataset'))
os.makedirs(UPLOAD_ROOT, exist_ok=True)
logger.info(f"UPLOAD_ROOT 绝对路径: {UPLOAD_ROOT}")

CREATE_BY = 1
CREATE_NAME = '颜暮凌'


def create_dataset_with_version(form: dict, files: list):
    conn = get_db_connection()
    try:
        conn.begin()

        # 1. 插入主表
        sql_ds = """
        INSERT INTO dataset (d_name, d_description, owner_type, owner_id,
                             d_status, create_name, create_by, create_time)
        VALUES (%s,%s,%s,%s,'未发布',%s,%s,now())
        """
        ds_params = (
            form['name'],
            form['desc'],
            form['ownerType'],
            int(form.get('teamId', 0)) if form['ownerType'] == 'team' else CREATE_BY,
            CREATE_NAME, CREATE_BY
        )
        with conn.cursor() as cur:
            cur.execute(sql_ds, ds_params)
            dataset_id = cur.lastrowid  # 获取数据集ID

        # 2. 插入版本表并处理文件
        for file in files:
            # 获取原始文件名的扩展名
            original_name = file.filename
            file_extension = os.path.splitext(original_name)[1]  # 获取文件扩展名，如 .txt, .csv
            logger.info(f"处理文件: {original_name}, 扩展名为: {file_extension}")

            # 使用版本名称作为新文件名，保留原始扩展名
            version_name = form['versionName']
            new_filename = f"{version_name}{file_extension}"
            logger.info(f"使用版本名称作为新文件名: {new_filename}")

            # 构建目标绝对路径
            target_abs_dir = os.path.join(UPLOAD_ROOT, str(CREATE_BY), form['name'])
            os.makedirs(target_abs_dir, exist_ok=True)
            target_abs_path = os.path.join(target_abs_dir, new_filename)
            logger.info(f"文件保存绝对路径: {target_abs_path}")

            # 临时保存文件
            tmp_abs_path = os.path.join(target_abs_dir, f'tmp_{new_filename}')
            file.save(tmp_abs_path)

            # 计算相对路径（相对于当前文件所在目录）
            current_file_dir = os.path.dirname(__file__)
            target_rel_path = os.path.relpath(target_abs_path, current_file_dir)
            logger.info(f"计算的相对路径: {target_rel_path}")

            # 插入版本记录，存储相对路径
            sql_dv = """
            INSERT INTO dataset_version (dataset_id, dv_infos, pv_id,
                                         dv_number, dv_name, dv_description,
                                         dv_status, dv_file_path,
                                         create_name, create_by)
            VALUES (%s,'{}',0,'',%s,%s,'未发布',%s,%s,%s)
            """
            with conn.cursor() as cur:
                cur.execute(sql_dv, (
                    dataset_id,
                    version_name,  # 使用版本名称
                    form['versionDesc'],
                    target_rel_path,  # 存储相对路径
                    CREATE_NAME, CREATE_BY
                ))

            # 移动临时文件到最终位置
            shutil.move(tmp_abs_path, target_abs_path)
            logger.info(f"文件移动完成: {tmp_abs_path} -> {target_abs_path}")

        conn.commit()
        logger.info(f"数据集 {dataset_id} 创建成功")
        return dataset_id
    except Exception as e:
        conn.rollback()
        logger.error(f"创建数据集时发生错误: {str(e)}", exc_info=True)
        raise e
    finally:
        conn.close()

# ========== 查询 ==========
def query_dataset_list(name=None, status=None, page=1, size=5):
    where = []
    params = []
    if name:
        where.append("d_name LIKE %s")
        params.append(f"%{name}%")
    if status:
        where.append("d_status = %s")
        params.append(status)

    conn = get_db_connection()
    sql_count = "SELECT COUNT(*) cnt FROM dataset"
    if where:
        sql_count += " WHERE " + " AND ".join(where)
    total = execute_query(sql_count, params, fetchone=True, conn=conn)['cnt']

    sql = """
    SELECT id,
           d_name          AS name,
           d_description   AS `desc`,
           owner_type      AS ownerType,
           owner_id        AS ownerId,
           d_status        AS status,
           DATE_FORMAT(create_time,'%%Y-%%m-%%d %%H:%%i:%%s') AS createTime
    FROM dataset
    """
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY id DESC LIMIT %s OFFSET %s"
    params.extend([size, (page - 1) * size])
    lst = execute_query(sql, params, conn=conn)
    conn.close()
    # 团队功能暂隐藏，teamName 留空
    for row in lst:
        row['teamName'] = ''
    return {'total': total, 'list': lst}

def query_all_teams():
    conn = get_db_connection()
    ret = execute_query("SELECT id, name FROM team", conn=conn)
    conn.close()
    return ret or []

# ========== 删除 ==========
def destroy_dataset(dataset_id: int):
    """
    事务：
    1. 改 dataset 状态
    2. 改所有 version 状态
    3. 删所有本地文件
    """
    conn = get_db_connection()
    try:
        conn.begin()

        # 1. 更新数据集状态
        execute_modify("UPDATE dataset SET d_status='已销毁' WHERE id=%s", (dataset_id,), conn)
        # 2. 更新所有版本状态
        execute_modify("UPDATE dataset_version SET dv_status='已销毁' WHERE dataset_id=%s", (dataset_id,), conn)

        # 3. 删除文件
        rows = execute_query("SELECT dv_file_path FROM dataset_version WHERE dataset_id=%s", (dataset_id,), conn=conn)
        logger.info(f"找到 {len(rows)} 个文件路径需要删除")

        for r in rows:
            try:
                # 获取数据库中存储的相对路径
                rel_path = r['dv_file_path']
                logger.info(f"数据库中存储的相对路径: {rel_path}")

                # 转换为绝对路径
                current_file_dir = os.path.dirname(__file__)
                abs_path = os.path.abspath(os.path.join(current_file_dir, rel_path))
                logger.info(f"转换后的绝对路径: {abs_path}")

                # 验证路径是否在UPLOAD_ROOT下
                if not os.path.commonprefix([abs_path, UPLOAD_ROOT]) == UPLOAD_ROOT:
                    logger.warning(f"路径安全检查失败，跳过删除: {abs_path}")
                    continue

                # 检查文件是否存在
                if os.path.exists(abs_path):
                    if os.path.isfile(abs_path):
                        os.remove(abs_path)
                        logger.info(f"成功删除文件: {abs_path}")
                    else:
                        logger.warning(f"路径不是文件，跳过删除: {abs_path}")
                else:
                    logger.warning(f"文件不存在，无法删除: {abs_path}")
            except Exception as e:
                logger.error(f"删除文件时出错: {str(e)}", exc_info=True)
                # 可以选择继续删除其他文件或抛出异常终止整个操作
                # raise e  # 取消注释以遇到错误时终止整个事务

        # 若文件夹空则删文件夹
        owner_dir = os.path.join(UPLOAD_ROOT, str(CREATE_BY))
        logger.info(f"开始清理空文件夹: {owner_dir}")

        for root, dirs, files in os.walk(owner_dir, topdown=False):
            try:
                if not os.listdir(root):  # 检查文件夹是否为空
                    os.rmdir(root)
                    logger.info(f"删除空文件夹: {root}")
            except Exception as e:
                logger.error(f"删除文件夹时出错: {str(e)}", exc_info=True)

        conn.commit()
        logger.info(f"数据集 {dataset_id} 销毁成功")
    except Exception as e:
        conn.rollback()
        logger.error(f"销毁数据集时发生错误: {str(e)}", exc_info=True)
        raise e
    finally:
        conn.close()