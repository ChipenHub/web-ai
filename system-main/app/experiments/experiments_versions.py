from db import execute_query, execute_modify, execute_insert
import re

class ExperimentVersionService:

    @staticmethod
    def _split_ids_field(ids_field):
        """把 '1 2 3' 或 '1,2,3' 之类的字符串切成 id list（字符串形式），并过滤空值"""
        if not ids_field:
            return []
        # 支持空格、逗号、分号分隔
        parts = re.split(r'[\s,;]+', ids_field.strip())
        return [p for p in parts if p]

    @staticmethod
    def _rows_by_ids_joined(table_sql, params):
        """
        执行已经构造好占位符的 SQL 并返回结果（简单封装）
        table_sql: 完整 SQL (字符串)，参数用 %s 占位
        params: tuple 参数
        """
        if not params:
            return []
        return execute_query(table_sql, params) or []

    @staticmethod
    def _pick_first_name_field(row, candidates):
        """
        从 row 中根据候选字段名列表挑一个存在的作为名称返回（优雅兼容不同列名）
        """
        if not row:
            return None
        for c in candidates:
            if c in row and row[c]:
                return row[c]
        return None

    @staticmethod
    def _build_in_clause_params(id_list):
        """给 id_list 构造占位符字符串和参数元组"""
        ids = list(id_list)
        if not ids:
            return None, ()
        placeholders = ','.join(['%s'] * len(ids))
        return placeholders, tuple(ids)

    @staticmethod
    def get_version_list(experiment_id):
        """
        查看某个实验的版本列表（只返回 status=1 的）
        :param experiment_id: 实验ID
        :return: 版本列表（字典形式的结果集）
        """
        sql = """
        SELECT id, experiment_id, version_number, version_name, description,
               parent_version_id, owner_type, owner_id,
               algorithm_ids, dataset_ids, 
               input_model_ids, output_model_ids,
               create_name, create_by, create_time,
               update_name, update_by, update_time,
               status, remark, run_time
        FROM experiment_versions
        WHERE experiment_id = %s AND status = 1
        ORDER BY create_time DESC
        """
        params = (experiment_id,)
        return execute_query(sql, params)

    # 文件：app/experiments/experiments_versions.py （或你放 ExperimentVersionService 的文件）
    import re
    from db import execute_query, execute_modify

    @staticmethod
    def get_versions_graph_by_experiment(experiment_id):
        """
        根据实验ID获取版本列表（只返回status=1的），并且关联算法/数据集/模型信息，
        使用 JOIN 一次性将版本表与基础表（algorithms/dataset/models）联合查询，
        构建 graph 的 nodes/edges 返回，供前端直接渲染。
        返回 dict: { "versions": [...], "graph": { "nodes": [...], "edges": [...] } }
        """

        # 1) 获取版本列表
        sql = """
            SELECT ev.id, ev.experiment_id, ev.version_number, ev.version_name, ev.description,
                   ev.parent_version_id, ev.owner_type, ev.owner_id,
                   ev.create_name, ev.create_by, ev.create_time,
                   ev.update_name, ev.update_by, ev.update_time,
                   ev.status, ev.remark, ev.run_time
            FROM experiment_versions ev
            WHERE ev.experiment_id = %s AND ev.status = 1
            ORDER BY ev.create_time DESC
            """
        versions = execute_query(sql, (experiment_id,)) or []

        # 2) 实验根节点
        exp_rows = execute_query("SELECT id, experiment_name FROM experiments WHERE id = %s", (experiment_id,)) or []
        experiment_name = exp_rows[0]['experiment_name'] if exp_rows else f"experiment_{experiment_id}"

        nodes, edges, node_ids_added = [], [], set()
        exp_node_id = f"exp_{experiment_id}"
        nodes.append({
            "id": exp_node_id,
            "label": experiment_name,
            "group": "Experiment",
            "data": {"experiment_id": experiment_id}
        })
        node_ids_added.add(exp_node_id)

        # 3) 一次性查所有关联算法
        alg_sql = """
            SELECT eva.experiment_version_id, av.id, av.a_id AS algorithms_id,
                   av.version_name, av.version_number, av.version_description,
                   a.a_name AS base_name, a.a_description AS base_description
            FROM experiment_version_algorithms eva
            JOIN algorithms_version av ON eva.algorithm_version_id = av.id
            LEFT JOIN algorithms a ON av.a_id = a.id
            WHERE eva.experiment_version_id IN %s
        """
        alg_rows = execute_query(alg_sql, (tuple([v['id'] for v in versions]) or (0,),)) or []

        # 4) 数据集
        ds_sql = """
            SELECT evd.experiment_version_id, dv.id, dv.dataset_id,
                   dv.dv_name, dv.dv_number, dv.dv_description, dv.dv_file_path,
                   d.d_name AS base_name, d.d_description AS base_description
            FROM experiment_version_datasets evd
            JOIN dataset_version dv ON evd.dataset_version_id = dv.id
            LEFT JOIN dataset d ON dv.dataset_id = d.id
            WHERE evd.experiment_version_id IN %s
        """
        ds_rows = execute_query(ds_sql, (tuple([v['id'] for v in versions]) or (0,),)) or []

        # 5) 模型
        mv_sql = """
            SELECT evm.experiment_version_id, mv.id, mv.m_id AS model_id,
                   mv.version_name, mv.version_number, mv.version_description, mv.version_file_path,
                   m.m_name AS base_name, m.m_description AS base_description
            FROM experiment_version_models evm
            JOIN models_version mv ON evm.model_version_id = mv.id
            LEFT JOIN model m ON mv.m_id = m.id
            WHERE evm.experiment_version_id IN %s
        """
        mv_rows = execute_query(mv_sql, (tuple([v['id'] for v in versions]) or (0,),)) or []

        # 分组
        alg_by_ver = {}
        for r in alg_rows:
            alg_by_ver.setdefault(r['experiment_version_id'], []).append(r)
        ds_by_ver = {}
        for r in ds_rows:
            ds_by_ver.setdefault(r['experiment_version_id'], []).append(r)
        mv_by_ver = {}
        for r in mv_rows:
            mv_by_ver.setdefault(r['experiment_version_id'], []).append(r)

        # 6) 遍历版本构建节点+边
        for v in versions:
            vid = v['id']
            ver_node_id = f"ver_{vid}"
            ver_label = v.get("version_name") or f"ver_{vid}"

            # version 节点
            if ver_node_id not in node_ids_added:
                nodes.append({
                    "id": ver_node_id,
                    "label": ver_label,
                    "group": "Version",
                    "data": v
                })
                node_ids_added.add(ver_node_id)

            # exp -> version
            edges.append({"from": exp_node_id, "to": ver_node_id, "label": "包含"})

            # parent -> child
            if v.get("parent_version_id"):
                edges.append({"from": f"ver_{v['parent_version_id']}", "to": ver_node_id, "label": "继承"})

            # algorithms
            v_algos = []
            for alg in alg_by_ver.get(vid, []):
                v_algos.append(alg)
                algo_node_id = f"algo_{alg['id']}"
                if algo_node_id not in node_ids_added:
                    label = f"{alg.get('base_name') or ''} ({alg.get('version_name') or ''})".strip()
                    nodes.append({"id": algo_node_id, "label": label, "group": "Algorithm", "data": alg})
                    node_ids_added.add(algo_node_id)
                edges.append({"from": ver_node_id, "to": algo_node_id, "label": "使用"})
            v["algorithms"] = v_algos

            # datasets
            v_datasets = []
            for ds in ds_by_ver.get(vid, []):
                v_datasets.append(ds)
                ds_node_id = f"data_{ds['id']}"
                if ds_node_id not in node_ids_added:
                    label = f"{ds.get('base_name') or ''} ({ds.get('dv_number') or ''})".strip()
                    nodes.append({"id": ds_node_id, "label": label, "group": "Dataset", "data": ds})
                    node_ids_added.add(ds_node_id)
                edges.append({"from": ver_node_id, "to": ds_node_id, "label": "使用"})
            v["datasets"] = v_datasets

            # models
            v_models = []
            for m in mv_by_ver.get(vid, []):
                v_models.append(m)
                m_node_id = f"model_{m['id']}"
                if m_node_id not in node_ids_added:
                    label = f"{m.get('base_name') or ''} ({m.get('version_name') or ''})".strip()
                    nodes.append({"id": m_node_id, "label": label, "group": "Model", "data": m})
                    node_ids_added.add(m_node_id)
                edges.append({"from": ver_node_id, "to": m_node_id, "label": "使用/生成"})
            v["models"] = v_models

        return {
            "versions": versions,
            "graph": {"nodes": nodes, "edges": edges}
        }

    @staticmethod
    def create_version(experiment_id, version_name, description,
                       parent_version_id, owner_type, owner_id,
                       algorithm_ids, dataset_ids,
                       model_ids,
                       create_name, create_by, run_time):
        """
        新建实验版本（含算法/数据集/模型关联）
        :return: 新建版本的ID
        """

        # 1. 插入主表 experiment_versions
        sql_main = """
        INSERT INTO experiment_versions
        (experiment_id, version_name, description, parent_version_id,
         owner_type, owner_id,
         create_name, create_by, update_name, update_by, run_time)
        VALUES (%s, %s, %s, %s,
                %s, %s,
                %s, %s, %s, %s, %s)
        """
        params_main = (
            experiment_id, version_name, description, parent_version_id,
            owner_type, owner_id,
            create_name, create_by, create_name, create_by, run_time
        )
        new_version_id = execute_insert(sql_main, params_main)  # 返回新插入ID

        # 2. 插入 experiment_version_algorithms
        if algorithm_ids:
            sql_algo = """
            INSERT INTO experiment_version_algorithms (experiment_version_id, algorithm_version_id)
            VALUES (%s, %s)
            """
            for algo_id in algorithm_ids:
                execute_modify(sql_algo, (new_version_id, algo_id))

        # 3. 插入 experiment_version_datasets
        if dataset_ids:
            sql_ds = """
            INSERT INTO experiment_version_datasets (experiment_version_id, dataset_version_id)
            VALUES (%s, %s)
            """
            for ds_id in dataset_ids:
                execute_modify(sql_ds, (new_version_id, ds_id))

        # 4. 插入 experiment_version_models（合并 input/output）
        if model_ids:
            sql_model = """
            INSERT INTO experiment_version_models (experiment_version_id, model_version_id)
            VALUES (%s, %s)
            """
            for mid in model_ids:
                execute_modify(sql_model, (new_version_id, mid))

        return new_version_id

    @staticmethod
    def get_version_detail_by_id(version_id):
        """
        返回单个版本详情（包含 algorithms_versions/dataset_version/model_versions 以及它们各自的 base 名称）
        返回结构示例：
        {
          "version": { ... ev row ... },
          "algorithms": [ {av row + base_name...}, ... ],
          "datasets": [ {dv row + base_name...}, ... ],
          "models": [ {mv row + base_name...}, ... ]
        }
        """
        # 1) 取版本基本信息
        sql = """
        SELECT ev.id, ev.experiment_id, ev.version, ev.version_name, ev.description,
               ev.parent_version_id, ev.owner_type, ev.owner_id,
               ev.create_name, ev.create_by, ev.create_time,
               ev.update_name, ev.update_by, ev.update_time,
               ev.status, ev.remark, ev.run_time, ev.dvc_hash
        FROM experiment_versions ev
        WHERE ev.id = %s AND ev.status = 1
        """
        rows = execute_query(sql, (version_id,)) or []
        if not rows:
            return None
        ev = rows[0]

        result = {
            "version": ev,
            "algorithms": [],
            "datasets": [],
            "models": []
        }

        # 2) 查询算法版本（JOIN 关联表 + 算法主表）
        alg_sql = """
            SELECT av.id, av.a_id AS algorithm_id, av.version_name, av.version_number, av.version_description,
                   av.version_status, av.version_script, av.create_name, av.create_time,
                   a.id AS base_id, a.a_name AS base_name, a.a_description AS base_description
            FROM experiment_version_algorithms eva
            JOIN algorithms_version av ON eva.algorithm_version_id = av.id
            LEFT JOIN algorithms a ON av.a_id = a.id
            WHERE eva.experiment_version_id = %s
        """
        alg_rows = execute_query(alg_sql, (version_id,)) or []
        result['algorithms'] = alg_rows

        # 3) 查询数据集版本（JOIN 关联表 + 数据集主表）
        ds_sql = """
            SELECT dv.id, dv.dataset_id, dv.dv_name, dv.dv_number, dv.dv_description, dv.dv_file_path,
                   d.id AS base_id, d.d_name AS base_name, d.d_description AS base_description
            FROM experiment_version_datasets evd
            JOIN dataset_version dv ON evd.dataset_version_id = dv.id
            LEFT JOIN dataset d ON dv.dataset_id = d.id
            WHERE evd.experiment_version_id = %s
        """
        ds_rows = execute_query(ds_sql, (version_id,)) or []
        result['datasets'] = ds_rows

        # 4) 查询模型版本（JOIN 关联表 + 模型主表）
        mv_sql = """
            SELECT mv.id, mv.m_id AS model_id, mv.version_number, mv.version_name, mv.version_description, mv.version_file_path,
                   mv.version_status, mv.metrics, mv.create_name, mv.create_time,
                   m.id AS base_id, m.m_name AS base_name, m.m_description AS base_description
            FROM experiment_version_models evm
            JOIN models_version mv ON evm.model_version_id = mv.id
            LEFT JOIN model m ON mv.m_id = m.id
            WHERE evm.experiment_version_id = %s
        """
        mv_rows = execute_query(mv_sql, (version_id,)) or []
        result['models'] = mv_rows

        return result

    @staticmethod
    def create_model_version(m_id, version_number, version_name,
                             version_description, version_file_path,
                             metrics, create_name, create_by):

        sql = """
        INSERT INTO models_version
        (m_id, version_number, version_name, version_description,
         version_file_path, metrics, create_name, create_by)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (
            m_id,
            version_number,
            version_name,
            version_description,
            version_file_path,
            metrics,
            create_name,
            create_by
        )
        return execute_modify(sql, params)