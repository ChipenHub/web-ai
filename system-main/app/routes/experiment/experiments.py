from flask import request, Blueprint, jsonify
import os
import subprocess
import time
import importlib.util
import yaml
import shutil
import mlflow, mlflow.sklearn, mlflow.pytorch, json
import pickle
import torch
# import xgboost as xgb
# import lightgbm as lgb
import tensorflow as tf
from sklearn.base import BaseEstimator
from pathlib import Path
from app.experiments.experiments_service import ExperimentService
from app.experiments.experiments_versions import ExperimentVersionService

# ------------------------- 可配置常量 -------------------------
UPLOAD_FOLDER = os.path.abspath("uploads")
MLRUNS_FOLDER = os.path.abspath("artifacts/mlruns")
WORKSPACE_ROOT = os.path.abspath("workspace")

experiment_bp = Blueprint("experiment_bp", __name__)


def _run(cmd, cwd=None, env=None):
    """执行系统命令"""
    env = env.copy() if env else os.environ.copy()
    result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True,
                            encoding="utf-8", errors="ignore")
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed: {' '.join(cmd)}\nSTDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )
    return result


# ------------------------- 新建实验 -------------------------
@experiment_bp.route("/experiments/create", methods=["POST"])
def create_experiment():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Missing JSON body"}), 400

        experiment_name = data.get("experiment_name")
        description = data.get("description", "")
        owner_type = data.get("owner_type", "个人")
        owner_id = data.get("owner_id", 0)
        create_name = data.get("create_name", "system")
        create_by = data.get("create_by", 0)



        if not experiment_name:
            return jsonify({"error": "experiment_name is required"}), 400

        # ----------------- 创建实验目录和 Git/DVC -----------------
        exp_dir = os.path.join(WORKSPACE_ROOT, experiment_name)
        if os.path.exists(exp_dir):
            return jsonify({"error": f"Experiment '{experiment_name}' already exists"}), 400

        os.makedirs(exp_dir, exist_ok=False)
        # subprocess.run(["git", "init"], cwd=exp_dir, check=True)
        # subprocess.run(["git", "config", "user.name", "AutoExperiment"], cwd=exp_dir, check=True)
        # subprocess.run(["git", "config", "user.email", "auto@experiments.local"], cwd=exp_dir, check=True)
        # subprocess.run(["dvc", "init", "--no-scm"], cwd=exp_dir, check=True)

        # ----------------- 写入数据库 -----------------
        experiment_id = ExperimentService.create_experiment(
            experiment_name=experiment_name,
            description=description,
            owner_type=owner_type,
            owner_id=owner_id,
            create_name=create_name,
            create_by=create_by
        )

        if not experiment_id:
            return jsonify({"error": "Failed to create experiment in database"}), 500

        return jsonify({
            "message": "Experiment created successfully",
            "experiment_id": experiment_id,
            "experiment_name": experiment_name,
            "path": exp_dir
        }), 200

    except subprocess.CalledProcessError as e:
        return jsonify({"error": f"Subprocess failed: {e}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ------------------------- 版本列表 -------------------------
@experiment_bp.route("/experiments/version/list", methods=["GET"])
def list_experiment_versions():
    try:
        experiment_id = request.args.get("experiment_id")
        if not experiment_id:
            return jsonify({"error": "experiment_id is required"}), 400

        # 从数据库读取版本列表
        versions = ExperimentVersionService.get_versions_by_experiment(experiment_id)

        return jsonify({
            "experiment_id": experiment_id,
            "versions": versions
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ------------------------- 获取版本图谱 -------------------------
@experiment_bp.route("/experiments/version/graph", methods=["GET"])
def graph_experiment_versions():
    try:
        experiment_id = request.args.get("experiment_id")
        if not experiment_id:
            return jsonify({"error": "experiment_id is required"}), 400

        result = ExperimentVersionService.get_versions_graph_by_experiment(experiment_id)

        return jsonify({
            "experiment_id": experiment_id,
            "versions": result.get("versions", []),
            "graph": result.get("graph", {"nodes": [], "edges": []})
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ------------------------- 实验列表 -------------------------
@experiment_bp.route("/experiments/list", methods=["GET"])
def list_experiments():
    try:
        # 改成 GET 参数而不是 JSON
        page = int(request.args.get("page", 1))
        page_size = int(request.args.get("page_size", 10))
        query_name = request.args.get("query_name", "")

        experiments, total = ExperimentService.get_experiment_list(page, page_size, query_name)

        return jsonify({
            "experiments": experiments,
            "total": total
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ------------------------- 根据版本ID获取单个版本 -------------------------
@experiment_bp.route("/experiments/version/<int:version_id>", methods=["GET"])
def get_experiment_version(version_id):
    try:
        # 1. 查询版本详细信息（含 algorithms/datasets/models）
        detail = ExperimentVersionService.get_version_detail_by_id(version_id)
        if not detail:
            return jsonify({"error": f"Version {version_id} not found"}), 404

        ev = detail['version']
        experiment_id = ev.get('experiment_id')

        # 2. 查询实验基本信息
        experiment = ExperimentService.get_experiment_by_id(experiment_id)
        if not experiment:
            return jsonify({"error": f"Experiment {experiment_id} not found"}), 404

        experiment_name = experiment["experiment_name"]
        exp_dir = os.path.join(WORKSPACE_ROOT, experiment_name)
        version_dir = os.path.join(exp_dir, str(version_id))

        # 3. 读取 pipeline.json
        pipeline_path = os.path.join(version_dir, "pipeline.json")
        pipeline_data = {}
        if os.path.exists(pipeline_path) and os.path.isfile(pipeline_path):
            with open(pipeline_path, "r", encoding="utf-8") as f:
                pipeline_data = json.load(f)

            # 遍历 stages，读取每个阶段的 config.yaml 和 algo.py
            for stage in pipeline_data.get("stages", []):
                stage_id = stage.get("id")
                if not stage_id:
                    continue
                stage_dir = os.path.join(version_dir, stage_id)

                config_path = os.path.join(stage_dir, "config.yaml")
                algo_path = os.path.join(stage_dir, "algo.py")

                config_content = None
                algo_script = None

                if os.path.exists(config_path):
                    with open(config_path, "r", encoding="utf-8") as f:
                        config_content = f.read()
                if os.path.exists(algo_path):
                    with open(algo_path, "r", encoding="utf-8") as f:
                        algo_script = f.read()

                stage["algoConfig"] = config_content
                stage["algoScript"] = algo_script

        # 4. 返回结果（增加 pipeline）
        response = {
            "version": detail['version'],
            "algorithms": detail.get('algorithms', []),
            "datasets": detail.get('datasets', []),
            "models": detail.get('models', []),
            "pipeline": pipeline_data
        }
        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ------------------------- 运行流水线实验 -------------------------
@experiment_bp.route("/experiments/run", methods=["POST"])
def run_pipeline_experiment():
    version_dir = None
    try:
        data = request.json

        experiment_id = data.get("experimentId")
        parent_version = data.get("versionId")
        version_name = data.get("versionName")
        version_description = data.get("description")
        stages = data.get("stages", [])
        algorithms = data.get("algorithms", [])
        datasets = data.get("datasets", [])
        models = data.get("models", [])

        if not experiment_id:
            return jsonify({"error": "experiment_id is required"}), 400
        if not stages:
            return jsonify({"error": "pipeline stages are required"}), 400

        # 先转成字典，方便按 id 查找（不修改 stages 本身）
        algo_dict = {a["id"]: a for a in algorithms}
        dataset_dict = {d["id"]: d for d in datasets}
        model_dict = {m["id"]: m for m in models}

        # ============ 0. 获取实验信息 ============
        experiment = ExperimentService.get_experiment_by_id(experiment_id)
        if not experiment:
            return jsonify({"error": f"Experiment {experiment_id} not found"}), 404

        experiment_name = experiment["experiment_name"]
        exp_dir = os.path.join(WORKSPACE_ROOT, experiment_name)
        os.makedirs(exp_dir, exist_ok=True)

        # ============ 1. 计算新版本号 ============
        versions = ExperimentVersionService.get_versions_by_experiment(experiment_id)
        if versions:
            max_version = max([int(v["id"]) for v in versions if v.get("id")])
            new_version = max_version + 1
        else:
            new_version = 1

        version_dir = os.path.join(exp_dir, str(new_version))
        if os.path.exists(version_dir):
            return jsonify({"error": f"Version folder '{new_version}' already exists"}), 400
        os.makedirs(version_dir, exist_ok=False)

        # 保存整个流水线配置（原始结构）
        pipeline_config_path = os.path.join(version_dir, "pipeline.json")
        with open(pipeline_config_path, "w", encoding="utf-8") as f:
            json.dump(stages, f, ensure_ascii=False, indent=2)

        # ============ 2. 按 stage 依次执行 ============
        stage_results = []
        stage_models = {}   # 保存 stage 输出模型路径（mid -> filePath）

        for stage_idx, stage in enumerate(stages):
            stage_id = stage.get("id")
            if not stage_id:
                raise Exception("每个 stage 必须带 id 字段")

            # --- 按需从算法/数据/模型资源表中通过 id 查找（不修改原 stages） ---
            algo_id = stage.get("algoId")
            algo = algo_dict.get(algo_id)
            if not algo:
                raise Exception(f"Stage {stage_id} 无效的算法 id: {algo_id}")

            ds_ids = stage.get("datasetIds", []) or []
            ds_list = [dataset_dict[ds_id] for ds_id in ds_ids if ds_id in dataset_dict]

            in_model_ids = stage.get("inputModelIds", []) or []
            in_models = [model_dict[mid] for mid in in_model_ids if mid in model_dict]

            out_model_ids = stage.get("outputModelIds", []) or []
            out_models = [model_dict[mid] for mid in out_model_ids if mid in model_dict]

            # ====== 开始运行流水线，一个阶段一个文件夹 ======
            stage_dir = os.path.join(version_dir, stage_id)
            os.makedirs(stage_dir, exist_ok=True)

            # --- 加载配置文件（优先 configContent, 否则 config） ---
            config_content = algo.get("configContent") or algo.get("config")
            if not config_content:
                raise Exception(f"Stage {stage_id} 缺少配置文件内容")
            config_path = os.path.join(stage_dir, "config.yaml")
            with open(config_path, "w", encoding="utf-8") as f:
                f.write(config_content)
            params = yaml.safe_load(config_content)

            # --- 加载算法脚本（优先 editorContent, 否则 version_script） ---
            algo_code = algo.get("editorContent") or algo.get("version_script") or algo.get("script")
            if not algo_code:
                raise Exception(f"Stage {stage_id} 缺少算法脚本内容")
            algo_path = os.path.join(stage_dir, "algo.py")
            with open(algo_path, "w", encoding="utf-8") as f:
                f.write(algo_code)

            spec = importlib.util.spec_from_file_location(f"algo_module_{stage_id}", algo_path)
            algo_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(algo_module)

            if not hasattr(algo_module, "train"):
                raise Exception(f"Stage {stage_id} 算法脚本缺少 train 方法")

            # --- 加载本阶段使用的数据集（传入算法的是 id->filePath 字典） ---
            data_dict = {}
            for ds in ds_list:
                fid = ds.get("id")
                fpath = ds.get("filePath") or ds.get("dv_file_path") or ds.get("file_path")
                if not fpath or not os.path.exists(fpath):
                    raise Exception(f"Stage {stage_id} 数据文件 {fpath} 不存在 (dataset id: {fid})")
                data_dict[fid] = fpath

            # --- 加载本阶段使用的模型的路径 ---
            input_model_dict = {}
            for im in in_models:
                mid = im.get("id")
                file_path = im.get("filePath") or im.get("version_file_path") or im.get("version_filepath")
                if not file_path or not os.path.exists(file_path):
                    raise Exception(f"Stage {stage_id} 数据文件 {file_path} 不存在 (dataset id: {mid})")
                input_model_dict[mid] = file_path


            # --- 输出模型占位，调用算法后会被填充为对象或路径 ---
            output_model_dict = {om.get("id"): None for om in out_models}

            # 运行算法（train 返回 output_model_dict, metrics）
            start_time = time.time()
            output_model_dict, metrics = algo_module.train(params, data_dict, input_model_dict, output_model_dict)
            end_time = time.time()
            run_time_seconds = int(end_time - start_time)

            # 判断是否为最后一个阶段（只有最后一个阶段的输出才写 DB）
            is_last_stage = (stage_idx == len(stages) - 1)

            # 保存输出模型并更新模型资源字典（model_dict）与 stage_models
            for mid, model_obj in list(output_model_dict.items()):
                model_file_path = None
                if model_obj is not None:
                    # 以 stage_id 和 mid 命名文件，防止覆盖（根据模型类型选择扩展名）
                    safe_mid = str(mid)
                    # 推断文件名后缀并保存
                    if isinstance(model_obj, torch.nn.Module):
                        model_file_path = os.path.join(stage_dir, f"{stage_id}_{safe_mid}_model.pth")
                        torch.save(model_obj.state_dict(), model_file_path)
                    elif isinstance(model_obj, BaseEstimator):
                        model_file_path = os.path.join(stage_dir, f"{stage_id}_{safe_mid}_model.pkl")
                        with open(model_file_path, "wb") as f:
                            pickle.dump(model_obj, f)
                    elif 'tensorflow' in globals() and isinstance(model_obj, tf.keras.Model):
                        model_file_path = os.path.join(stage_dir, f"{stage_id}_{safe_mid}_model.h5")
                        model_obj.save(model_file_path)
                    else:
                        model_file_path = os.path.join(stage_dir, f"{stage_id}_{safe_mid}_model.pkl")
                        with open(model_file_path, "wb") as f:
                            pickle.dump(model_obj, f)

                    # -- 如果是最后一个阶段，则写库（create_model_version）
                    if is_last_stage:
                        base_info = model_dict.get(mid, {})  # 从全局字典里取
                        ExperimentVersionService.create_model_version(
                            m_id=mid,
                            version_number=str(new_version),
                            version_name=base_info.get("model_name") or f"{stage_id}_{mid}_model_v{new_version}",
                            version_description=base_info.get("description") or "流水线输出模型版本",
                            version_file_path=model_file_path,
                            metrics=json.dumps(metrics, ensure_ascii=False),
                            create_name=data.get("user", "system"),
                            create_by=data.get("user_id", 0),
                        )

                    # -- 更新传入的 models 资源列表对应项（作为中间件：更新 filePath），供后续阶段使用
                    if mid in model_dict:
                        model_dict[mid]["filePath"] = model_file_path
                        # 也保持其他可能的字段兼容：version_file_path
                        model_dict[mid]["version_file_path"] = model_file_path



            stage_results.append({
                "stage_id": stage_id,
                "metrics": metrics,
                "output_models": output_model_dict,
                "run_time": run_time_seconds
            })

        # ============ 3. 保存数据库（版本信息） ============
        parent_version_id = None if parent_version == "root" else parent_version
        ExperimentVersionService.create_version(
            experiment_id=experiment_id,
            version_name=version_name or f"pipeline_version_{new_version}",
            description=version_description,
            parent_version_id=parent_version_id,
            owner_type=data.get("owner_type", "个人"),
            owner_id=data.get("owner_id", 0),
            algorithm_ids= algorithms,
            dataset_ids= datasets,
            model_ids= models,
            create_name=data.get("user", "system"),
            create_by=data.get("user_id", 0),
            run_time=sum([r["run_time"] for r in stage_results])
        )

        return jsonify({
            "status": "ok",
            "experiment_id": experiment_id,
            "version": new_version,
            "version_name": version_name,
            "version_dir": version_dir,
            "stages": stage_results
        }), 200

    except Exception as e:
        if version_dir and os.path.exists(version_dir):
            shutil.rmtree(version_dir, ignore_errors=True)
        return jsonify({"error": str(e)}), 500
