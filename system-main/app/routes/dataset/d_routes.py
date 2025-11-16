from flask import Blueprint, request, jsonify
from app.dataset.d_service import (
    query_dataset_list, destroy_dataset, create_dataset_with_version
)

dataset_bp = Blueprint('dataset', __name__)

@dataset_bp.route('/upload', methods=['POST'])
def upload():
    """
    兼容 el-upload ：
    取 form 中字段 + files 列表
    """
    try:
        form = {
            'name': request.form.get('name'),
            'desc': request.form.get('desc'),
            'ownerType': request.form.get('ownerType'),
            'teamId': request.form.get('teamId'),
            'versionName': request.form.get('versionName'),
            'versionDesc': request.form.get('versionDesc')
        }
        files = request.files.getlist('files')
        if not files:
            return jsonify({'code': 400, 'msg': '未选择文件'}), 400

        ds_id = create_dataset_with_version(form, files)
        return jsonify({'code': 0, 'msg': 'success', 'data': {'datasetId': ds_id}})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500

# 查询
@dataset_bp.route('/list', methods=['GET'])
def dataset_list():
    try:
        name = request.args.get('name') or None
        status = request.args.get('status') or None
        page = int(request.args.get('current', 1))
        size = int(request.args.get('pageSize', 5))
        data = query_dataset_list(name=name, status=status, page=page, size=size)
        return jsonify({'code': 0, 'data': data})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500

# 删除
@dataset_bp.route('/destroy/<int:dataset_id>', methods=['POST'])
def dataset_destroy(dataset_id):
    try:
        destroy_dataset(dataset_id)
        return jsonify({'code': 0, 'msg': '已销毁'})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500