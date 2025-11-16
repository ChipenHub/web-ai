# app/routes/model_routes.py
from flask import Blueprint, request, jsonify
from app.models.model_logic import (
    get_models,
    create_model,
    delete_model,
    get_model,
    update_model
)
from app.models.model_version import (
    get_model_version,
    download_model_file,
    get_model_versions,
    create_model_version,
    update_model_version_status
)

model_bp = Blueprint('model', __name__)


# 获取模型列表
@model_bp.route('/models', methods=['GET'])
def list_models():
    try:
        name = request.args.get('name')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10))
        models, total = get_models(name, page, page_size)

        if models is None:
            return jsonify({
                'status': 'error',
                'message': '获取模型列表失败',
                'data': []
            }), 500

        return jsonify({
            'status': 'success',
            'message': '获取模型列表成功',
            'data': models,
            'total': total,
            'page': page,
            'page_size': page_size
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取模型列表失败: {str(e)}',
            'data': []
        }), 500


# 创建模型
@model_bp.route('/models', methods=['POST'])
def create_new_model():
    try:
        # 支持multipart/form-data和JSON两种格式
        if request.content_type and 'multipart/form-data' in request.content_type:
            # 处理文件上传
            name = request.form.get('name')
            description = request.form.get('description')
            owner_type = request.form.get('ownerType')  # 注意前端发送的是ownerType
            team_id = request.form.get('teamId')
            model_file = request.files.get('model_file')

            # 设置owner_id，如果是团队则使用team_id，否则使用默认值1（个人）
            # 处理团队ID：如果是字符串格式（如't1'），提取数字部分；如果是数字字符串，直接转换
            if team_id:
                if isinstance(team_id, str) and team_id.startswith('t'):
                    # 提取't1'中的数字部分
                    owner_id = int(team_id[1:])
                else:
                    owner_id = int(team_id)
            else:
                owner_id = 1

            # 处理文件上传
            model_file_path = None
            if model_file and model_file.filename:
                import os
                from werkzeug.utils import secure_filename

                # 创建上传目录
                upload_dir = os.path.join(os.path.dirname(__file__), '..', 'uploads', 'models')
                os.makedirs(upload_dir, exist_ok=True)

                # 保存文件
                filename = secure_filename(model_file.filename)
                file_path = os.path.join(upload_dir, filename)
                model_file.save(file_path)
                model_file_path = file_path
        else:
            # 处理JSON数据
            data = request.json
            name = data.get('name')
            description = data.get('description')
            owner_type = data.get('owner_type')
            owner_id = data.get('owner_id')
            model_file_path = data.get('model_file_path')

        if not name or not owner_type:
            return jsonify({'status': 'error', 'message': '缺少必要字段'}), 400

        model_id = create_model(name, description, owner_type, owner_id, model_file_path)
        if model_id:
            return jsonify({
                'status': 'success',
                'message': '模型创建成功',
                'data': {'model_id': model_id}
            }), 201
        else:
            return jsonify({'status': 'error', 'message': '模型创建失败'}), 500

    except Exception as e:
        return jsonify({'status': 'error', 'message': f'创建失败: {str(e)}'}), 500


# 删除模型
@model_bp.route('/models/<int:model_id>', methods=['DELETE'])
def delete_a_model(model_id):
    result = delete_model(model_id)
    if result:
        return jsonify({
            'status': 'success',
            'message': '删除模型成功'
        }), 200
    else:
        return jsonify({
            'status': 'error',
            'message': '模型不存在'
        }), 404


# 获取模型详情
@model_bp.route('/models/<int:model_id>', methods=['GET'])
def get_model_details(model_id):
    try:
        model = get_model(model_id)
        if model:
            return jsonify({
                'status': 'success',
                'message': '获取模型详情成功',
                'data': model
            })
        else:
            return jsonify({
                'status': 'error',
                'message': '模型不存在',
                'data': None
            }), 404
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取模型详情失败: {str(e)}',
            'data': None
        }), 500


# 更新模型
@model_bp.route('/models/<int:model_id>', methods=['PUT'])
def update_a_model(model_id):
    data = request.json
    name = data.get('name')
    description = data.get('description')
    owner_type = data.get('owner_type')
    owner_id = data.get('owner_id')

    if not name or not owner_type or not owner_id:
        return jsonify({'error': 'Missing required fields'}), 400

    result = update_model(model_id, name, description, owner_type, owner_id)
    if result:
        return jsonify({'message': 'Model updated successfully'}), 200
    else:
        return jsonify({'error': 'Failed to update model'}), 500


# 获取模型版本列表
@model_bp.route('/models/<int:model_id>/versions', methods=['GET'])
def list_model_versions(model_id):
    try:
        name = request.args.get('name')
        status = request.args.get('status')
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10))
        versions, total = get_model_versions(model_id, name, status, page, page_size)

        if versions is None:
            return jsonify({
                'status': 'error',
                'message': '获取模型版本列表失败',
                'data': []
            }), 500

        return jsonify({
            'status': 'success',
            'message': '获取模型版本列表成功',
            'data': versions,
            'total': total,
            'page': page,
            'page_size': page_size
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取模型版本列表失败: {str(e)}',
            'data': []
        }), 500


# 创建模型版本
@model_bp.route('/models/<int:model_id>/versions', methods=['POST'])
def create_new_model_version(model_id):
    data = request.json
    version_name = data.get('version_name')
    version_description = data.get('version_description')
    version_file_path = data.get('version_file_path')
    tags = data.get('tags', [])

    if not version_name or not version_file_path:
        return jsonify({'error': 'Missing required fields'}), 400

    version_id = create_model_version(model_id, version_name, version_description, version_file_path, tags)
    if version_id:
        return jsonify({'message': 'Model version created successfully', 'version_id': version_id}), 201
    else:
        return jsonify({'error': 'Failed to create model version'}), 500


# 获取模型版本详情
@model_bp.route('/models/<int:model_id>/versions/<int:version_id>', methods=['GET'])
def get_model_version_details(model_id, version_id):
    try:
        version = get_model_version(model_id, version_id)
        if version:
            return jsonify({
                'status': 'success',
                'message': '获取模型版本详情成功',
                'data': version
            })
        else:
            return jsonify({
                'status': 'error',
                'message': '模型版本不存在',
                'data': None
            }), 404
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取模型版本详情失败: {str(e)}',
            'data': None
        }), 500


# 更新模型版本状态
@model_bp.route('/models/<int:model_id>/versions/<int:version_id>/status', methods=['PUT'])
def update_model_version_status_route(model_id, version_id):
    try:
        data = request.json
        status = data.get('status')

        if not status:
            return jsonify({
                'status': 'error',
                'message': 'Missing required fields: status'
            }), 400

        # 状态值映射：前端发送的英文状态映射为数据库中的中文状态
        status_mapping = {
            'published': '已发布',
            'unpublished': '未发布'
        }

        db_status = status_mapping.get(status)
        if not db_status:
            return jsonify({
                'status': 'error',
                'message': f'Invalid status: {status}. Valid values are: published, unpublished'
            }), 400

        result = update_model_version_status(version_id, db_status)
        if result:
            return jsonify({
                'status': 'success',
                'message': 'Model version status updated successfully',
                'data': {'status': status}
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to update model version status'
            }), 500
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Server error: {str(e)}'
        }), 500


# 下载模型文件
@model_bp.route('/models/<int:model_id>/versions/<int:version_id>/file', methods=['GET'])
def download_model_file_route(model_id, version_id):
    file_path = download_model_file(version_id)
    if file_path:
        return jsonify({'file_path': file_path}), 200
    else:
        return jsonify({'error': 'Model file not found'}), 404