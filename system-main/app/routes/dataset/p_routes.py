from flask import Blueprint, request, jsonify
from app.dataset.p_service import *

processed_bp = Blueprint('processed',  __name__)

@processed_bp.get("/page")
def page():
    name = request.args.get("name", "")
    page = int(request.args.get("current", 1))
    size = int(request.args.get("pageSize", 10))
    return jsonify(get_page(name, page, size))

@processed_bp.post("/create")
def create():
    data = request.get_json()
    # 把前端字段映射到数据库字段
    insert_data = {
        "dv_infos": json.dumps(data.get("dv_infos") or []),
        "p_name": data["p_name"],
        "p_description": data["p_description"],
        "create_by": data["create_by"],
        "create_name": data["create_name"]
    }
    new_id = createData(insert_data)
    return jsonify({"ok": new_id is not None, "id": new_id})

@processed_bp.get('/get/<int:pid>')
def get_processed(pid):
    try:
        return jsonify(get_processed_by_id(pid))
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": "内部错误"}), 500