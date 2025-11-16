import json
import os
import shutil
import subprocess
import tempfile
import yaml
import logging
import pymysql

from db import execute_query, execute_modify, get_db_connection

def init_logger():
    """独立初始化日志，确保配置生效"""
    logger = logging.getLogger(__name__)
    # 清除现有处理器（避免被其他配置干扰）
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    # 设置日志级别（DEBUG级别，确保所有日志都能输出）
    logger.setLevel(logging.CRITICAL + 1)
    # 定义日志格式（增加模块/函数信息，便于定位）
    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(module)s:%(funcName)s - %(message)s'
    )
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.DEBUG)  # 控制台输出所有级别日志
    # 添加处理器
    logger.addHandler(console_handler)
    # 避免日志传播到根日志（防止重复输出）
    logger.propagate = False
    return logger

# 初始化日志（确保优先执行）
logger = init_logger()


TABLE = "processed_version"

# 获取当前脚本所在目录的绝对路径
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
logger.info(f"初始化：当前脚本目录 = {CURRENT_DIR}")

UPLOAD_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'dataset'))
os.makedirs(UPLOAD_ROOT, exist_ok=True)
logger.info(f"数据集存储根目录：{UPLOAD_ROOT}")


def fmt_time(rows):
    for r in rows:
        if r.get("create_time"):
            r["create_time"] = r["create_time"].strftime("%Y-%m-%d %H:%M:%S")
        if r.get("update_time"):
            r["update_time"] = r["update_time"].strftime("%Y-%m-%d %H:%M:%S")
    return rows


def get_page(processed_id: int, name: str = "", page: int = 1, size: int = 10):
    where = f"WHERE processed_id = {processed_id}"
    if name:
        where += f" AND pv_name LIKE '%{name}%'"
    total = execute_query(f"SELECT COUNT(*) c FROM {TABLE} {where}")[0]["c"]
    offset = (page - 1) * size
    rows = execute_query(
        f"SELECT * FROM {TABLE} {where} ORDER BY id DESC LIMIT {offset},{size}"
    )
    fmt_time(rows)
    # 反序列化 JSON 字段
    for r in rows:
        r["mv_info"] = json.loads(r["mv_info"]) if r["mv_info"] else {}
        r["pv_result"] = json.loads(r["pv_result"]) if r["pv_result"] else {}
    return {"total": total, "records": rows}


def get_detail(_id: int):
    row = execute_query(
        f"SELECT * FROM {TABLE} WHERE id = %s", (_id,), fetchone=True
    )
    if row:
        fmt_time([row])
        row["mv_info"] = json.loads(row["mv_info"]) if row["mv_info"] else {}
        row["pv_result"] = json.loads(row["pv_result"]) if row["pv_result"] else {}
    return row


# ---------- 私有辅助 ----------
def _get_dv_path_list(dv_ids: list):
    """根据 dv_id 列表拿到所有 dv_file_path，并转换为绝对路径"""
    logger.info(f"开始获取数据集路径，dv_ids: {dv_ids}")
    if not dv_ids:
        logger.warning("dv_ids 列表为空")
        return []

    placeholders = ','.join(['%s'] * len(dv_ids))
    sql = f"SELECT dv_file_path FROM dataset_version WHERE id IN ({placeholders})"
    rows = execute_query(sql, dv_ids)

    abs_paths = []
    for r in rows:
        rel_path = r['dv_file_path']  # 例如  ..\..\dataset\1\bank\bankfull.csv
        # 关键：先把相对路径解析成真正相对于 BACKEND_DIR 的路径
        rel_path = os.path.normpath(rel_path)  # 去掉多余的斜杠/反斜杠
        # 以 BACKEND_DIR 为基准，解析 .. 等符号
        abs_path = os.path.normpath(os.path.join(CURRENT_DIR, rel_path))

        logger.info(f"转换相对路径 {rel_path} -> 绝对路径 {abs_path}")

        if not os.path.exists(abs_path):
            logger.error(f"数据集文件不存在: {abs_path}")
            raise FileNotFoundError(f"数据集文件不存在: {abs_path}")
        abs_paths.append(abs_path)

    logger.info(f"成功获取 {len(abs_paths)} 个有效数据集文件路径")
    return abs_paths


def _get_p_name(p_id: int):
    logger.info(f"获取p_id={p_id}对应的p_name")
    row = execute_query("SELECT p_name FROM processed WHERE id=%s", (p_id,), fetchone=True)
    p_name = row['p_name'] if row else None
    if p_name:
        logger.info(f"p_id={p_id} 对应的p_name: {p_name}")
    else:
        logger.warning(f"未找到p_id={p_id}对应的p_name")
    return p_name


def _build_input_file(dv_path_list: list):
    """多文件合并/单文件直接返回（已确保是绝对路径）"""
    logger.info(f"开始构建输入文件，文件数量: {len(dv_path_list)}")

    if len(dv_path_list) == 1:
        file_path = dv_path_list[0]
        logger.info(f"单文件模式，直接使用: {file_path}")
        return file_path

    # 多文件合并逻辑
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.csv')
    logger.info(f"多文件模式，创建临时文件: {tmp.name}")

    for idx, dv_path in enumerate(dv_path_list):
        logger.debug(f"合并第 {idx + 1}/{len(dv_path_list)} 个文件: {dv_path}")
        with open(dv_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if i == 0 and idx != 0:  # 跳过其余 header
                    logger.debug(f"跳过文件 {dv_path} 的表头")
                    continue
                tmp.write(line.encode('utf-8'))
    tmp.close()

    logger.info(f"多文件合并完成，临时文件: {tmp.name}")
    return tmp.name

logger = logging.getLogger(__name__)

def _get_file_stats(file_path: str) -> dict:
    """按文件类型返回统计信息"""
    if not os.path.exists(file_path):
        logger.warning(f"文件不存在，无法统计: {file_path}")
        return {"file_type": "unknown", "stats": {}}

    # 1. 获取文件扩展名（统一转为小写）
    file_ext = os.path.splitext(file_path)[1].lower()
    stats = {}

    # 2. 结构化数据（CSV/TSV/TXT表格）
    if file_ext in ['.csv', '.tsv'] or (file_ext == '.txt' and 'table' in file_path.lower()):
        rows = 0
        columns = 0
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for idx, line in enumerate(f):
                    line = line.strip()
                    if not line:
                        continue
                    # CSV按逗号分隔，TSV按制表符分隔
                    delimiter = ';' if file_ext in ['.csv', '.txt'] else '\t'
                    if idx == 0:
                        columns = len(line.split(delimiter))
                    rows += 1
            stats = {"rows": rows, "columns": columns}
        except Exception as e:
            logger.error(f"统计结构化文件失败: {str(e)}")
            stats = {"rows": 0, "columns": 0}
        return {"file_type": "structured", "stats": stats}

    # 3. 图像文件（JPG/PNG/PNG等）
    elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.gif']:
        try:
            from PIL import Image  # 需安装 pillow: pip install pillow
            with Image.open(file_path) as img:
                width, height = img.size
                mode = img.mode  # 色彩模式（RGB/Gray等）
                size_kb = os.path.getsize(file_path) / 1024  # 文件大小(KB)
            stats = {"width": width, "height": height, "mode": mode, "size_kb": round(size_kb, 2)}
        except Exception as e:
            logger.error(f"统计图像文件失败: {str(e)}")
            stats = {"width": 0, "height": 0, "mode": "unknown", "size_kb": 0}
        return {"file_type": "image", "stats": stats}

    # 4. Excel文件（.xls和.xlsx）
    elif file_ext in ['.xls', '.xlsx']:
        try:
            import pandas as pd  # 需安装 pandas: pip install pandas
            # 读取Excel文件
            df = pd.read_excel(file_path)
            # 获取工作表数量
            excel_file = pd.ExcelFile(file_path)
            sheet_count = len(excel_file.sheet_names)
            # 获取行列数（基于第一个工作表）
            rows, columns = df.shape
            # 文件大小
            size_kb = os.path.getsize(file_path) / 1024

            stats = {
                "sheets": sheet_count,
                "rows": rows,
                "columns": columns,
                "size_kb": round(size_kb, 2)
            }
        except Exception as e:
            logger.error(f"统计Excel文件失败: {str(e)}")
            stats = {"sheets": 0, "rows": 0, "columns": 0, "size_kb": 0}
        return {"file_type": "excel", "stats": stats}

    # 5. 非结构化文本（纯TXT，非表格）
    elif file_ext == '.txt':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                char_count = len(content)  # 字符数
                line_count = len([l for l in content.split('\n') if l.strip()])  # 有效行数
                word_count = len(content.split())  # 单词数（按空格分割）
            stats = {"char_count": char_count, "line_count": line_count, "word_count": word_count}
        except Exception as e:
            logger.error(f"统计文本文件失败: {str(e)}")
            stats = {"char_count": 0, "line_count": 0, "word_count": 0}
        return {"file_type": "unstructured_text", "stats": stats}

    # 6. 其他未知类型
    else:
        size_kb = os.path.getsize(file_path) / 1024
        stats = {"size_kb": round(size_kb, 2)}
        return {"file_type": "unknown", "stats": stats}


# ---------- 主入口 ----------
def run_process_pipeline(data: dict):
    logger.info("====== 开始执行处理流程 ======")
    logger.debug(f"输入数据: {json.dumps(data, ensure_ascii=False)}")

    # 定义变量存储最终结果，供插入数据库使用
    final_path = None  # 最终文件绝对路径
    raw_file_info = None  # 原始数据统计
    cleaned_file_info = None  # 处理后数据统计
    target_output_filename = None  # 从YAML提取的完整输出文件名（含后缀）
    target_file_ext = ".csv"  # 目标文件后缀（默认.csv，避免解析失败）

    try:
        # 1. 基本字段处理（不变）
        create_by = int(data['create_by'])
        p_id = int(data['p_id'])
        pv_name = data['pv_name']
        pv_config_file = data['pv_config_file'].strip('"').replace('\\n', '\n')
        mv_info = json.loads(data['mv_info'])
        dv_ids = [int(x) for x in str(data['dv_ids']).split(',')]

        # 提取表所需的其他字段（不变）
        pv_description = data.get('pv_description', '')
        create_name = data.get('create_name', '')
        if not create_name:
            logger.warning("create_name 为空，可能导致插入失败")

        logger.info(f"基本参数 - create_by: {create_by}, p_id: {p_id}, pv_name: {pv_name}")
        logger.debug(f"dv_ids列表: {dv_ids}")
        logger.debug(f"mv_info内容: {json.dumps(mv_info, ensure_ascii=False)}")

        # 2. 数据集文件路径 + 统计原始数据信息（不变）
        dv_path_list = _get_dv_path_list(dv_ids)
        if not dv_path_list:
            logger.error("未找到任何数据集文件")
            return {'code': 400, 'msg': 'dv_ids 未找到任何数据集'}
        raw_file_info = _get_file_stats(dv_path_list[0])

        # 3. 解析yaml + 提取目标输出文件名/后缀（修改：只提取后缀，忽略文件名）
        logger.info("开始解析YAML配置")
        cfg = yaml.safe_load(pv_config_file)

        # 校验pipeline节点（不变）
        if 'pipeline' not in cfg:
            logger.error("YAML配置中缺少pipeline节点")
            return {'code': 400, 'msg': 'YAML 配置中缺少 pipeline 节点'}
        pipeline = cfg['pipeline']

        # 解析output.file，只提取后缀，忽略文件名
        if 'output' in cfg and 'file' in cfg['output']:
            target_output_filename = cfg['output']['file'].strip()  # 如"测试1_result.xls"
            if target_output_filename:
                # 只提取后缀（含.，如".xls"），忽略文件名部分
                target_file_ext = os.path.splitext(target_output_filename)[1].lower()
                logger.info(f"从YAML提取目标输出后缀: {target_file_ext}")
        else:
            logger.warning("YAML配置中缺少output.file节点，将使用默认.csv后缀")

        logger.info(f"解析到pipeline，包含 {len(pipeline)} 个步骤")
        logger.debug(f"pipeline内容: {json.dumps(pipeline, ensure_ascii=False)}")

        # 4. 构造输入（不变）
        cur_input = _build_input_file(dv_path_list)
        logger.info(f"输入文件准备完成: {cur_input}")

        # 5. 逐 step 运行（不变，临时文件仍使用目标后缀）
        for step_idx, step in enumerate(pipeline):
            step_name = step['script']
            params = step.get('params') or {}
            logger.info(f"====== 执行步骤 {step_idx + 1}/{len(pipeline)}: {step_name} ======")
            logger.debug(f"步骤参数: {json.dumps(params, ensure_ascii=False)}")

            # 获取脚本路径（不变）
            script_path = _match_script_path(step_name, mv_info)
            if not script_path:
                logger.error(f"未找到脚本: {step_name}")
                return {'code': 404, 'msg': f'未找到脚本: {step_name}'}

            # 生成临时输出文件（用目标后缀）
            tmp_out = tempfile.mktemp(suffix=target_file_ext)
            logger.info(f"临时输出文件: {tmp_out}")

            # 构建命令（不变）
            cmd = ['python', script_path, '--input', cur_input, '--output', tmp_out]
            for k, v in params.items():
                cmd.append(f'--{k}')
                cmd.append(str(v))
            logger.info(f"执行命令: {' '.join(cmd)}")

            # 执行脚本并捕获输出（不变）
            ret = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace'
            )

            # 输出执行结果（不变）
            logger.debug(f"脚本 {step_name} 标准输出: {ret.stdout}")
            logger.debug(f"脚本 {step_name} 错误输出: {ret.stderr}")

            if ret.returncode != 0:
                logger.error(f"脚本 {step_name} 运行失败，返回码: {ret.returncode}")
                return {
                    'code': 500,
                    'msg': f'script={step_name} 运行失败',
                    'err': ret.stderr,
                    'stdout': ret.stdout,
                    'path': script_path
                }

            logger.info(f"脚本 {step_name} 运行成功")
            cur_input = tmp_out

        # 6. 结果处理（核心修改：始终使用pv_name+目标后缀作为最终文件名）
        logger.info("开始处理最终结果")
        p_name = _get_p_name(p_id)
        if not p_name:
            logger.error(f"p_id={p_id} 不存在")
            return {'code': 400, 'msg': 'p_id 不存在'}

        target_dir = os.path.join(
            CURRENT_DIR, '..', '..', 'processed',
            str(create_by), p_name
        )
        os.makedirs(target_dir, exist_ok=True)
        logger.info(f"目标目录: {target_dir}")

        # 确定最终文件名：始终使用pv_name+目标后缀，忽略YAML中的output.file
        final_filename = f'{pv_name}{target_file_ext}'
        final_path = os.path.join(target_dir, final_filename)

        shutil.move(cur_input, final_path)
        logger.info(f"最终文件已保存至: {final_path}")

        # 7. 准备数据库插入数据（不变）
        cleaned_file_info = _get_file_stats(final_path)

        # 转换为相对路径（不变）
        pv_result_file = os.path.relpath(final_path, CURRENT_DIR)
        pv_result_file = pv_result_file.replace('/', '\\')

        # 构建pv_result JSON数据（不变）
        pv_result = {
            "raw_data": raw_file_info,
            "cleaned_data": cleaned_file_info,
            "output_files": 1
        }

        # 8. 插入数据库（不变）
        insert_sql = f"""
        INSERT INTO {TABLE} (
            processed_id, mv_info, pv_name, pv_description, 
            pv_yaml_file, pv_result, pv_result_file, create_name, create_by
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            p_id,
            json.dumps(mv_info, ensure_ascii=False),
            pv_name,
            pv_description,
            pv_config_file,
            json.dumps(pv_result, ensure_ascii=False),
            pv_result_file,
            create_name,
            create_by
        )

        logger.info(f"准备插入数据库: {insert_sql}")
        logger.debug(f"插入参数: {params}")

        execute_modify(insert_sql, params)
        logger.info("数据已成功插入processed_version表")

        logger.info("====== 处理流程执行成功 ======")
        return {
            'code': 200,
            'msg': 'pipeline 运行成功',
            'file': final_path,
            'pv_result': pv_result
        }

    except Exception as e:
        logger.error(f"处理流程发生异常: {str(e)}", exc_info=True)
        return {'code': 500, 'msg': str(e)}


def _match_script_path(script_name, mv_info):
    logger.debug(f"匹配脚本路径: {script_name}")
    for mv in mv_info:
        if mv['mv_name'] == script_name:
            script_path = os.path.normpath(
                os.path.join(CURRENT_DIR, mv['mv_file_path'])
            )
            logger.debug(f"匹配到脚本路径: {script_path}")
            return script_path
    logger.warning(f"未找到脚本 {script_name} 的路径")
    return None


def get_related_datasets(processed_id):
    """
    根据处理记录ID查询关联的数据集列表
    适配pymysql数据库驱动的实现
    """
    logger.info(f"=== 开始查询关联数据集，processed_id: {processed_id} ===")
    conn = None
    cursor = None
    try:
        # 1. 获取数据库连接（使用项目已有的get_db_connection函数）
        logger.debug("获取数据库连接...")
        conn = get_db_connection()
        if not conn:
            logger.error("无法建立数据库连接")
            return (False, "数据库连接失败")

        # 2. 创建字典游标（pymysql专用方式）
        # 关键修复：使用pymysql的DictCursor创建游标
        logger.debug("创建字典游标...")
        cursor = conn.cursor(cursor=pymysql.cursors.DictCursor)
        if not cursor:
            logger.error("无法创建数据库游标")
            return (False, "创建游标失败")

        # 3. 查询processed表获取dv_infos
        logger.debug(f"查询processed表，ID: {processed_id}")
        cursor.execute("SELECT dv_infos FROM processed WHERE id = %s", (processed_id,))
        processed = cursor.fetchone()
        logger.debug(f"processed表查询结果: {processed}")

        # 处理无数据情况
        if not processed:
            logger.info(f"未找到ID为{processed_id}的processed记录")
            return (True, [])
        if not processed.get('dv_infos'):
            logger.info(f"processed记录的dv_infos字段为空")
            return (True, [])

        # 4. 解析dv_infos JSON数据
        try:
            dv_infos = json.loads(processed['dv_infos'])
            # 统一转换为列表格式
            if isinstance(dv_infos, dict):
                dv_infos = [dv_infos]
                logger.debug("将dv_infos从字典转换为列表")
            if not isinstance(dv_infos, list):
                logger.warning("dv_infos解析后不是列表类型")
                return (True, [])
        except json.JSONDecodeError as e:
            logger.error(f"dv_infos JSON解析失败: {str(e)}")
            return (True, [])

        # 5. 提取dv_id列表
        dv_ids = []
        for item in dv_infos:
            if isinstance(item, dict) and 'dv_id' in item:
                dv_ids.append(str(item['dv_id']))

        if not dv_ids:
            logger.info("未从dv_infos中提取到有效dv_id")
            return (True, [])
        logger.debug(f"提取到dv_ids: {dv_ids}")

        # 6. 查询关联的dataset_id
        placeholders = ', '.join(['%s'] * len(dv_ids))
        dataset_version_sql = f"""
            SELECT DISTINCT dataset_id 
            FROM dataset_version 
            WHERE id IN ({placeholders})
        """
        logger.debug(f"执行dataset_version查询: {dataset_version_sql}")
        cursor.execute(dataset_version_sql, tuple(dv_ids))
        dataset_versions = cursor.fetchall()

        dataset_ids = [item['dataset_id'] for item in dataset_versions]
        if not dataset_ids:
            logger.info("未查询到关联的dataset_id")
            return (True, [])
        logger.debug(f"提取到dataset_ids: {dataset_ids}")

        # 7. 查询数据集名称
        placeholders = ', '.join(['%s'] * len(dataset_ids))
        dataset_sql = f"""
            SELECT id, d_name 
            FROM dataset 
            WHERE id IN ({placeholders})
        """
        logger.debug(f"执行dataset查询: {dataset_sql}")
        cursor.execute(dataset_sql, tuple(dataset_ids))
        datasets = cursor.fetchall()

        logger.info(f"查询完成，找到{len(datasets)}个关联数据集")
        return (True, datasets)

    except pymysql.MySQLError as e:
        logger.error(f"MySQL错误: {str(e)}", exc_info=True)
        return (False, f"数据库操作失败: {str(e)}")
    except Exception as e:
        logger.error(f"查询过程发生异常: {str(e)}", exc_info=True)
        return (False, f"查询失败: {str(e)}")
    finally:
        # 关键修复：pymysql连接关闭方式
        # 1. 关闭游标
        if cursor:
            try:
                cursor.close()
                logger.debug("游标已关闭")
            except Exception as e:
                logger.warning(f"关闭游标时出错: {str(e)}")

        # 2. 关闭连接（pymysql不需要is_connected()检查）
        if conn:
            try:
                conn.close()
                logger.debug("数据库连接已关闭")
            except Exception as e:
                logger.warning(f"关闭数据库连接时出错: {str(e)}")


def create_dataset_version(request_data: dict) -> int:
    """创建数据集版本核心逻辑（完整版）"""
    logger.info("=" * 50)
    logger.info("【Service层】开始执行创建数据集版本核心逻辑")

    # 1. 参数校验
    logger.info("【Service层】步骤1：校验必要参数")
    required_fields = ["dataset_id", "pv_id", "dv_name", "create_by", "processed_id"]
    for field in required_fields:
        if field not in request_data or not request_data[field]:
            raise ValueError(f"缺少必要参数：{field}")

    dataset_id   = int(request_data["dataset_id"])
    pv_id        = int(request_data["pv_id"])
    dv_name      = request_data["dv_name"].strip()
    dv_description = request_data.get("dv_description", "").strip()
    create_by    = int(request_data["create_by"])
    create_name  = request_data.get("create_name", "")
    processed_id = request_data["processed_id"]

    logger.info(f"【Service层】提取参数完成："
                f"dataset_id={dataset_id}, pv_id={pv_id}, dv_name={dv_name}, "
                f"create_by={create_by}, processed_id={processed_id}")

    # ---------- 事务开始 ----------
    conn = None
    try:
        conn = get_db_connection()
        logger.info(f"【Service层】步骤2：成功获取数据库连接，连接对象：{id(conn)}")
        conn.begin()
        logger.info("【Service层】已开启数据库事务")

        # 2.1 查询关联数据
        dataset_name = _get_dataset_name(conn, dataset_id)
        logger.info(f"【Service层】从dataset表查询到数据集名称：{dataset_name}")

        dv_infos = _get_dv_infos_from_processed(conn, processed_id)
        logger.info(f"【Service层】从processed表查询到dv_infos：{dv_infos}")

        source_file_path = _get_source_file_path(conn, pv_id)
        logger.info(f"【Service层】从processed_version表查询到源文件路径：{source_file_path}")

        # 2.2 文件复制
        target_file_path = _build_target_file_path(
            create_by=create_by,
            dataset_name=dataset_name,
            dv_name=dv_name,
            source_file=source_file_path
        )
        db_file_path = _build_db_file_path(
            create_by=create_by,
            dataset_name=dataset_name,
            dv_name=dv_name,
            source_file=source_file_path
        )
        logger.info(f"【Service层】目标文件路径：{target_file_path}")
        logger.info(f"【Service层】数据库存储路径：{db_file_path}")

        _copy_source_file(source_file_path, target_file_path)
        logger.info("【Service层】文件复制完成")

        # 2.3 插入 dataset_version
        version_id = _insert_dataset_version(
            conn=conn,
            dataset_id=dataset_id,
            pv_id=pv_id,
            dv_infos=dv_infos,
            dv_name=dv_name,
            dv_description=dv_description,
            create_by=create_by,
            create_name=create_name,
            dv_file_path=db_file_path
        )
        logger.info(f"【Service层】插入dataset_version表成功，新记录ID：{version_id}")

        # 2.4 更新 processed_version.d_ids
        logger.info("【Service层】步骤2.4：更新processed_version表的d_ids字段")
        _append_dataset_id_to_processed_version(conn, pv_id, dataset_id)
        logger.info(f"【Service层】已将dataset_id={dataset_id}追加到pv_id={pv_id}的d_ids字段")

        # 提交事务
        conn.commit()
        logger.info("【Service层】数据库事务提交成功")
        logger.info("=" * 50)
        return version_id

    except Exception as e:
        if conn:
            conn.rollback()
            logger.error(f"【Service层】事务回滚，原因：{str(e)}")
        raise
    finally:
        if conn:
            conn.close()
            logger.info(f"【Service层】数据库连接（{id(conn)}）已关闭")
        logger.info("=" * 50)


# ------------------------------------------------------------------
# 以下两个函数直接放在同一个文件即可（或拆到 DAO 层）
# ------------------------------------------------------------------
def _append_dataset_id_to_processed_version(conn, pv_id: int, dataset_id: int):
    """把 dataset_id 去重追加到 processed_version.d_ids"""
    cursor = conn.cursor()
    select_sql = "SELECT d_ids FROM processed_version WHERE id = %s FOR UPDATE"
    cursor.execute(select_sql, (pv_id,))
    row = cursor.fetchone()
    if not row:
        raise ValueError(f"processed_version 记录不存在，pv_id={pv_id}")

    d_ids_str = row[0] or ""
    d_ids = {int(i) for i in d_ids_str.split(",") if i.strip().isdigit()}
    d_ids.add(dataset_id)
    new_d_ids = ",".join(map(str, sorted(d_ids)))

    update_sql = "UPDATE processed_version SET d_ids = %s WHERE id = %s"
    cursor.execute(update_sql, (new_d_ids, pv_id))
    cursor.close()


# 新增：查询数据集名称的辅助函数
def _get_dataset_name(conn, dataset_id: int) -> str:
    """从dataset表查询数据集名称"""
    sql = "SELECT d_name FROM dataset WHERE id = %s"
    logger.info(f"【辅助函数】执行SQL查询dataset表：{sql}，参数：(dataset_id={dataset_id})")

    with conn.cursor() as cur:
        cur.execute(sql, (dataset_id,))
        result = cur.fetchone()

    if not result or not result[0]:
        raise ValueError(f"dataset_id={dataset_id} 未查询到数据集名称")

    return result[0].strip()


def _get_dv_infos_from_processed(conn, processed_id: str) -> str:
    """从processed表查询dv_infos，使用索引访问元组结果"""
    sql = "SELECT dv_infos FROM processed WHERE id = %s"
    logger.info(f"【辅助函数】执行SQL查询processed表：{sql}，参数：(processed_id={processed_id})")

    with conn.cursor() as cur:
        cur.execute(sql, (processed_id,))
        result = cur.fetchone()  # 结果是元组，不是字典

    # 使用索引0访问第一个字段的值
    if not result or not result[0]:
        logger.warning(f"【辅助函数】processed_id={processed_id} 未查询到dv_infos，返回空数组")
        return json.dumps([])
    return json.dumps(result[0])


def _get_source_file_path(conn, pv_id: int) -> str:
    """从processed_version表查询pv_result_file，使用索引访问元组结果"""
    sql = "SELECT pv_result_file FROM processed_version WHERE id = %s"
    logger.info(f"【辅助函数】执行SQL查询processed_version表：{sql}，参数：(pv_id={pv_id})")

    with conn.cursor() as cur:
        cur.execute(sql, (pv_id,))
        result = cur.fetchone()  # 结果是元组，不是字典

    # 使用索引0访问第一个字段的值
    if not result or not result[0]:
        raise FileNotFoundError(f"pv_id={pv_id} 未查询到源文件路径（pv_result_file）")

    source_path = result[0]
    # 关键修复：以脚本所在目录（CURRENT_DIR）为基准，解析相对路径
    if not os.path.isabs(source_path):
        # 拼接 CURRENT_DIR 和 相对路径，再规范化（处理 ../ 等符号）
        source_path = os.path.normpath(os.path.join(CURRENT_DIR, source_path))
        logger.info(f"【辅助函数】源文件路径为相对路径，转换为绝对路径：{source_path}")

    if not os.path.exists(source_path):
        raise FileNotFoundError(f"源文件不存在：{source_path}")
    return source_path


def _build_target_file_path(create_by: int, dataset_name: str, dv_name: str, source_file: str) -> str:
    """构建目标文件的绝对路径，用于实际文件存储"""
    file_ext = os.path.splitext(source_file)[1]
    # 调整路径结构为：UPLOAD_ROOT/create_by/dataset_name/dv_name.ext
    target_dir = os.path.join(UPLOAD_ROOT, str(create_by), dataset_name)
    target_filename = f"{dv_name}{file_ext}".replace("/", "_")
    target_path = os.path.join(target_dir, target_filename)

    logger.info(f"【辅助函数】构建目标路径详情："
                f"扩展名={file_ext}, 目标目录={target_dir}, 目标文件名={target_filename}")
    return target_path


# 新增：构建数据库存储的相对路径
def _build_db_file_path(create_by: int, dataset_name: str, dv_name: str, source_file: str) -> str:
    """构建存入数据库的相对路径：../../dataset/create_by/dataset_name/dv_name.ext"""
    file_ext = os.path.splitext(source_file)[1]
    # 构建相对路径
    relative_path = os.path.normpath(
        os.path.join(
            "../../dataset",
            str(create_by),
            dataset_name,
            f"{dv_name}{file_ext}".replace("/", "_")
        )
    )
    # 确保使用Unix风格的路径分隔符
    return relative_path.replace(os.sep, "/")


def _copy_source_file(source_path: str, target_path: str) -> None:
    """复制源文件到目标路径（确保目标文件夹存在）"""
    logger.info(f"【辅助函数】开始复制文件：源路径={source_path} -> 目标路径={target_path}")

    # 提取目标文件所在的文件夹路径
    target_dir = os.path.dirname(target_path)

    # 创建目标文件夹（包括所有不存在的父文件夹）
    os.makedirs(target_dir, exist_ok=True)
    logger.info(f"【辅助函数】确保目标文件夹存在：{target_dir}")

    # 执行文件复制
    shutil.copy2(source_path, target_path)
    logger.info(f"【辅助函数】文件复制成功，目标文件大小：{os.path.getsize(target_path)} 字节")


def _insert_dataset_version(conn, **kwargs) -> int:
    """插入dataset_version表"""
    sql = """
    INSERT INTO dataset_version (
        dataset_id, dv_infos, pv_id, dv_name, dv_description,
        dv_status, dv_file_path, create_name, create_by
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        kwargs["dataset_id"], kwargs["dv_infos"], kwargs["pv_id"],
        kwargs["dv_name"], kwargs["dv_description"], "未发布",
        kwargs["dv_file_path"], kwargs["create_name"] or "未知创建人", kwargs["create_by"]
    )

    logger.info(f"【辅助函数】执行SQL插入dataset_version表：{sql}")
    logger.info(f"【辅助函数】插入参数：{params}")

    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.lastrowid