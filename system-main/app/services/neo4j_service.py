from flask import Blueprint, jsonify
import os
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, List, Tuple
# 使用 py2neo 替代 neo4j 驱动
from py2neo import Graph as Py2NeoGraph, Node as Py2NeoNode, Relationship as Py2NeoRel

# ------------------------- 可配置常量 -------------------------
UPLOAD_FOLDER = os.path.abspath("uploads")
MLRUNS_FOLDER = os.path.abspath("artifacts/mlruns")
WORKSPACE_ROOT = os.path.abspath("workspace")

# Neo4j 连接配置
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "123456789")

# ------------------------- 图结构模型 -------------------------
@dataclass
class Node:
    label: str
    key: str
    props: Dict

@dataclass
class Relation:
    src_key: str
    src_label: str
    rel_type: str
    dst_key: str
    dst_label: str
    props: Dict

@dataclass
class Graph:
    nodes: List[Node]
    rels: List[Relation]

MODEL_EXTS = {".pkl", ".pt", ".pth", ".onnx", ".h5", ".joblib", ".sav"}
DATA_EXTS = {".csv", ".tsv", ".parquet", ".json", ".txt", ".npy", ".npz"}
ALGO_EXTS = {".py", ".ipynb", ".sh"}



#---------------------------根据前端传入来生成血缘图谱--------------------------------------
def build_graph_from_payload(data: dict) -> Graph:

    nodes: Dict[Tuple[str, str], Node] = {}
    rels: List[Relation] = []

    def upsert(label: str, key: str, props: Dict):
        nk = (label, key)
        if nk not in nodes:
            nodes[nk] = Node(label=label, key=key, props=dict(props))
        else:
            nodes[nk].props.update(props)

    experiment_name = data.get("experiment_name")
    version_id = data.get("version_id")
    parent_version_id = data.get("parent_version_id")
    algorithm = data.get("algorithm", {})
    dataset = data.get("dataset", {})
    models = data.get("models", [])  # 🔹 这里假设前端传的是一个列表


    # 1. Experiment 节点
    exp_key = f"experiment:{experiment_name}"

    # 2. Version 节点
    ver_key = f"version:{experiment_name}:{version_id}"
    now_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    upsert("Version", ver_key, {"id": version_id, "created_at": now_time})
    upsert("Version", ver_key, {"id": version_id})

    # 3. Experiment -> Version
    rels.append(Relation(exp_key, "Experiment", "HAS_VERSION", ver_key, "Version", {}))

    # 4. Parent Version
    if parent_version_id:
        ver_key = f"version:{experiment_name}:{version_id}"
        parent_key = f"version:{experiment_name}:{parent_version_id}"
        rels.append(Relation(ver_key, "Version", "DERIVES_FROM", parent_key, "Version", {}))

    # 5. Algorithm
    if algorithm:
        algo_key = f"algorithm:{algorithm.get('id', algorithm.get('version_name', 'unknown'))}:{algorithm.get('version_name')}"
        upsert("Algorithm", algo_key, algorithm)
        rels.append(Relation(ver_key, "Version", "USES_ALGORITHM", algo_key, "Algorithm", {}))

    # 6. Dataset
    if dataset:
        data_key = f"dataset:{dataset.get('id', dataset.get('name', 'unknown'))}"
        upsert("Dataset", data_key, dataset)
        rels.append(Relation(ver_key, "Version", "USES_DATASET", data_key, "Dataset", {}))

    # 7. Models，添加注册状态字段
    for model in models:
        model_key = f"model:{model.get('id', model.get('version_name', 'unknown'))}"
        model_props = dict(model)
        model_props["registered"] = False  # 默认为未注册
        upsert("Model", model_key, model_props)
        rels.append(Relation(ver_key, "Version", "GENERATES_MODEL", model_key, "Model", {}))

    return Graph(nodes=list(nodes.values()), rels=rels)


#---------------------------创建实验进入数据库--------------------------------------
def neo4j_create_experiment(experiment_name: str, description: str, tags: str, owner: str):
    """
    新建实验节点，保存到 Neo4j
    :param experiment_name: 实验名称
    :param description: 实验描述
    :param tags: 标签（可以是逗号分隔的字符串，或者前端传数组拼接）
    :param owner: 负责人
    """
    g = Py2NeoGraph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    exp_key = f"experiment:{experiment_name}"
    now_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    exp_props = {
        "name": experiment_name,
        "description": description,
        "tags": tags,
        "owner": owner,
        "created_at": now_time,
    }

    node = Py2NeoNode("Experiment", key=exp_key, **exp_props)
    g.merge(node, "Experiment", "key")  # 以 key 唯一
    return {
        "message": "实验创建成功",
        "experiment": exp_props
    }




# ------------------------- 写入 Neo4j (py2neo 版本) -------------------------
def neo4j_save_graph(graph: Graph):
    g = Py2NeoGraph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    # 保存节点
    for node in graph.nodes:
        n = Py2NeoNode(node.label, key=node.key, **node.props)
        g.merge(n, node.label, "key")

    # 保存关系
    for rel in graph.rels:
        src_node = g.nodes.match(rel.src_label, key=rel.src_key).first()
        dst_node = g.nodes.match(rel.dst_label, key=rel.dst_key).first()
        if src_node and dst_node:
            r = Py2NeoRel(src_node, rel.rel_type, dst_node, **rel.props)
            g.merge(r)
