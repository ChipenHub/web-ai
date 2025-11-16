from flask import Blueprint, request, jsonify, send_file, current_app
from pathlib import Path
from app.dataset.dv_service import (
    get_version_page,
    add_version,
    toggle_publish,
    destroy,
    get_version_detail,
    list_undestroy_tree
)

dv_bp = Blueprint('dv', __name__)

# 分页 + 筛选
@dv_bp.route('/page', methods=['GET'])
def page():
    try:
        dataset_id = int(request.args.get('datasetId'))
        current = int(request.args.get('current', 1))
        size    = int(request.args.get('size', 10))
        dv_name = request.args.get('dv_name') or None
        dv_status = request.args.get('dv_status') or None
        data = get_version_page(dataset_id, current, size, dv_name, dv_status)
        return jsonify({'code': 0, 'data': data})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500

# 新增
@dv_bp.route('/add', methods=['POST'])
def add():
    try:
        dataset_id = request.json.get('datasetId')
        dv_name    = request.json.get('dv_name')
        dv_desc    = request.json.get('dv_description')
        # 登录用户可从 g.user 取，这里先写死
        create_by, create_name = 1, 'admin'
        add_version(dataset_id, dv_name, dv_desc, create_by, create_name)
        return jsonify({'code': 0, 'msg': 'success'})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500

# 发布 / 取消发布 单接口
@dv_bp.route('/publish', methods=['POST'])
def publish():
    try:
        id      = request.json.get('id')
        publish = request.json.get('publish')   # true:已发布  false:未发布
        status  = '已发布' if publish else '未发布'
        toggle_publish(id, status)
        return jsonify({'code': 0, 'msg': 'success'})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500

# 批量销毁（未测试）
@dv_bp.route('/batch/destroy', methods=['POST'])
def batch_destroy():
    try:
        ids = request.json          # List[int]
        destroy(ids)
        return jsonify({'code': 0, 'msg': 'success'})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500

# 查看详情
@dv_bp.route('/detail/<int:id>', methods=['GET'])
def detail(id):
    try:
        row = get_version_detail(id)
        if not row:
            return jsonify({'code': 404, 'msg': '记录不存在'}), 404
        return jsonify({'code': 0, 'data': row})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500


@dv_bp.get("/tree")
def undestroy():
    return jsonify(list_undestroy_tree())

# 下载数据文件
@dv_bp.get('/download')
def download_file_by_path():
    raw = request.args.get("path")
    print(f"[download] raw  = {raw!r}")
    if not raw:
        return jsonify({"msg": "缺少 path 参数"}), 400

    # 1. 统一分隔符
    rel = raw.replace("\\", "/")
    print(f"[download] normalized = {rel!r}")

    # 2. 适配前端：去掉固定前缀 ../../method/
    prefix = "../../dataset/"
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
                    Path(__file__).resolve().parent.parent.parent.parent / "dataset")  # 少一级 parent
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
                     mimetype="text/csv")