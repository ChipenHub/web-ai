from flask import Blueprint, request, jsonify, send_file
from app.dataset.mv_service import *
import json
from pathlib import Path

mv_bp = Blueprint('mv', __name__)

@mv_bp.get("/page")
def page():
    method_id = request.args.get("methodId") or request.args.get("method_id")
    name = request.args.get("name", "")
    status = request.args.get("status", "")
    page = int(request.args.get("current", 1))
    size = int(request.args.get("pageSize", 10))
    return jsonify(get_page(method_id, name, status, page, size))

@mv_bp.post("/publish")
def publish():
    data = request.get_json()
    rows = toggle_publish(data["id"], data["publish"])
    return jsonify({"ok": rows is not None and rows > 0})

@mv_bp.get("/detail/<int:_id>")
def detail(_id):
    return jsonify(get_detail(_id))

@mv_bp.get("/download")
def download_file_by_path():
    raw = request.args.get("path")
    print(f"[download] raw  = {raw!r}")
    if not raw:
        return jsonify({"msg": "缺少 path 参数"}), 400

    # 1. 统一分隔符
    rel = raw.replace("\\", "/")
    print(f"[download] normalized = {rel!r}")

    # 2. 适配前端：去掉固定前缀 ../../method/
    prefix = "../../method/"
    if rel.startswith(prefix):
        rel = rel[len(prefix):]          # 得到 1/bank/xxx.py
        print(f"[download] after strip prefix = {rel!r}")
    else:
        # 如果前端偶尔传了正确短路径，直接放行
        print(f"[download] 无需处理，继续用 = {rel!r}")

    # 3. 仍然禁止其它形式的 ..
    if ".." in rel:
        return jsonify({"msg": "非法路径"}), 400

    # 4. 基目录：backend/method
    base_dir = Path(current_app.config.get("SCRIPT_STORAGE_ROOT") or
                    Path(__file__).resolve().parent.parent.parent.parent / "method")  # 少一级 parent
    base_dir = base_dir.resolve()
    print(f"[download] base_dir = {base_dir!s}")

    # 5. 解析并校验
    target = (base_dir / rel).resolve()
    print(f"[download] resolved target = {target!s}")
    if not str(target).startswith(str(base_dir)):
        return jsonify({"msg": "路径越界"}), 400
    if not target.is_file():
        return jsonify({"msg": "文件不存在"}), 404

    print(f"[download] 发送文件 = {target!s}")
    return send_file(target,
                     as_attachment=True,
                     download_name=target.name,
                     mimetype="text/x-python")

@mv_bp.post("/create")
def create():
    data = request.get_json()
    insert_data = {
        "method_id": data["methodId"],
        "mv_info": json.dumps(data.get("mvInfo") or {}),      # 只 dumps 一次
        "mv_params": json.dumps(data.get("scriptParams") or {}),
        "mv_name": data["versionName"],
        "mv_description": data["versionDesc"],
        "create_by": data["createBy"],
        "create_name": data["createName"],
        "scriptContent": data["scriptContent"]
    }
    new_id = create_version(insert_data)
    return jsonify({"ok": new_id is not None, "id": new_id})

@mv_bp.get("/all")
def all_versions():
    method_id = request.args.get("methodId")
    if not method_id:
        return jsonify([])
    return jsonify(get_all_versions(int(method_id)))

@mv_bp.get("/content/<int:version_id>")
def get_script_content(version_id):
    """
    返回：
    {
      "content": "<脚本全文>",
      "mv_params": {"reg_param": "1", "test_size": "0.2", ...}
    }
    若版本无参数，则 mv_params 为 {}
    """
    row = get_detail(version_id)
    if not row or not row.get("mv_file_path"):
        return {"msg": "版本不存在或未上传脚本"}, 404

    # 1. 读脚本内容
    content = get_version_script_content(version_id)

    # 2. 参数（库表字段里存的是 JSON 字符串）
    params = {}
    if row.get("mv_params"):
        try:
            params = json.loads(row["mv_params"])
        except Exception:
            pass

    return jsonify({"content": content, "mv_params": params})