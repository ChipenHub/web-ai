# app/routes/algorithm_routes.py
from flask import Blueprint, request, jsonify, current_app
from app.algorithms.algorithm_logic import AlgorithmLogic
from app.algorithms.algorithm_version import AlgorithmVersionLogic
import os

algorithm_bp = Blueprint('algorithm', __name__)


@algorithm_bp.route('/algorithms', methods=['GET'])
def list_algorithms():
    """获取算法列表"""
    name = request.args.get('name', '')
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    owner_type = request.args.get('owner_type', '')
    owner_id = request.args.get('owner_id', type=int)
    tag_id = request.args.get('tag_id', '')

    algorithms, total = AlgorithmLogic.get_algorithms(
        name=name,
        page=page,
        page_size=page_size,
        owner_type=owner_type,
        owner_id=owner_id,
        tag_id=tag_id
    )

    return jsonify({
        'status': 'success',
        'data': algorithms,
        'total': total,
        'page': page,
        'page_size': page_size
    })


@algorithm_bp.route('/algorithms', methods=['POST'])
def create_new_algorithm():
    """创建算法"""
    data = request.json if request.is_json else request.form

    # 提取参数
    name = data.get('name')
    description = data.get('description', '')
    owner_type = data.get('owner_type')
    owner_id = int(data.get('owner_id', 1))
    create_name = data.get('create_name', '未知用户')
    create_by = int(data.get('create_by', 1))
    tags = data.get('tags', [])
    script_content = data.get('algorithm_script', '')
    version_name = data.get('version_name', f"{name}初始版本")
    version_description = data.get('version_description', '')

    # 参数验证
    if not all([name, owner_type, owner_id, create_by, script_content]):
        return jsonify({
            'status': 'error',
            'message': '缺少必要参数：名称、归属类型、归属ID、创建人ID和脚本内容为必填项'
        }), 400

    try:
        algorithm_id = AlgorithmLogic.create_algorithm(
            name=name,
            description=description,
            owner_type=owner_type,
            owner_id=owner_id,
            create_name=create_name,
            create_by=create_by,
            tags=tags,
            script_content=script_content,
            version_name=version_name,
            version_description=version_description
        )

        if algorithm_id:
            return jsonify({
                'status': 'success',
                'message': '算法创建成功',
                'algorithm_id': algorithm_id
            }), 201
        else:
            return jsonify({
                'status': 'error',
                'message': '创建算法失败'
            }), 500

    except Exception as e:
        current_app.logger.error(f"创建算法异常: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'服务器错误: {str(e)}'
        }), 500


@algorithm_bp.route('/algorithms/<int:algorithm_id>', methods=['DELETE'])
def delete_an_algorithm(algorithm_id):
    """删除算法"""
    try:
        result = AlgorithmLogic.delete_algorithm(algorithm_id)
        if result:
            return jsonify({
                'status': 'success',
                'message': '算法删除成功'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': '算法不存在或删除失败'
            }), 404
    except Exception as e:
        current_app.logger.error(f"删除算法异常: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'服务器错误: {str(e)}'
        }), 500


@algorithm_bp.route('/algorithms/<int:algorithm_id>', methods=['GET'])
def get_algorithm_details(algorithm_id):
    """获取算法详情"""
    algorithm = AlgorithmLogic.get_algorithm_by_id(algorithm_id)
    if algorithm:
        return jsonify({
            'status': 'success',
            'data': algorithm
        })
    else:
        return jsonify({
            'status': 'error',
            'message': '算法不存在'
        }), 404


@algorithm_bp.route('/algorithms/<int:algorithm_id>/versions', methods=['GET'])
def list_algorithm_versions(algorithm_id):
    """获取算法版本列表"""
    name = request.args.get('name', '')
    status = request.args.get('status', '')
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))

    versions, total = AlgorithmVersionLogic.get_algorithm_versions(
        algorithm_id=algorithm_id,
        name=name,
        status=status,
        page=page,
        page_size=page_size
    )

    return jsonify({
        'status': 'success',
        'data': versions,
        'total': total,
        'page': page,
        'page_size': page_size
    })


@algorithm_bp.route('/algorithms/<int:algorithm_id>/versions', methods=['POST'])
def create_new_algorithm_version(algorithm_id):
    """创建算法版本"""
    data = request.json if request.is_json else request.form

    # 提取参数
    version_name = data.get('version_name')
    description = data.get('version_description', '')  # 前端发送的是 version_description
    tags = data.get('tags', [])
    script_content = data.get('algorithm_script', '')
    create_by = data.get('create_by')
    create_name = data.get('create_name', '未知用户')
    inherited_from = data.get('inherited_from')

    # 类型转换
    if create_by:
        try:
            create_by = int(create_by)
        except (ValueError, TypeError):
            create_by = None

    if inherited_from:
        try:
            inherited_from = int(inherited_from)
        except (ValueError, TypeError):
            inherited_from = None

    # 参数验证
    if not all([version_name, script_content, create_by]):
        return jsonify({
            'status': 'error',
            'message': '缺少必要参数：版本名称、脚本内容和创建人ID为必填项'
        }), 400

    try:
        result = AlgorithmVersionLogic.create_version(
            algorithm_id=algorithm_id,
            version_name=version_name,
            description=description,
            tags=tags,
            script_content=script_content,
            create_by=create_by,
            create_name=create_name,
            inherited_from=inherited_from
        )

        if result:
            return jsonify({
                'status': 'success',
                'message': '版本创建成功',
                'data': result
            }), 201
        else:
            return jsonify({
                'status': 'error',
                'message': '创建版本失败，可能算法不存在'
            }), 500

    except Exception as e:
        current_app.logger.error(f"创建版本异常: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'服务器错误: {str(e)}'
        }), 500


@algorithm_bp.route('/algorithms/<int:algorithm_id>/versions/<int:version_id>', methods=['GET'])
def get_algorithm_version_details(algorithm_id, version_id):
    """获取版本详情"""
    version = AlgorithmVersionLogic.get_version_by_id(algorithm_id, version_id)
    if version:
        return jsonify({
            'status': 'success',
            'data': version
        })
    else:
        return jsonify({
            'status': 'error',
            'message': '版本不存在'
        }), 404


@algorithm_bp.route('/algorithms/<int:algorithm_id>/versions/<int:version_id>', methods=['DELETE'])
def delete_algorithm_version(algorithm_id, version_id):
    """删除版本"""
    try:
        result = AlgorithmVersionLogic.delete_version(algorithm_id, version_id)
        if result:
            return jsonify({
                'status': 'success',
                'message': '版本删除成功'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': '版本不存在或删除失败'
            }), 404
    except Exception as e:
        current_app.logger.error(f"删除版本异常: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'服务器错误: {str(e)}'
        }), 500


@algorithm_bp.route('/algorithms/<int:algorithm_id>/versions/<int:version_id>/status', methods=['PUT'])
def update_algorithm_version_status_route(algorithm_id, version_id):
    """更新版本状态"""
    data = request.json

    status = data.get('status')
    update_by = data.get('update_by')
    update_name = data.get('update_name', '未知用户')

    # 类型转换
    if update_by:
        try:
            update_by = int(update_by)
        except (ValueError, TypeError):
            update_by = None

    if not status or update_by is None:
        return jsonify({
            'status': 'error',
            'message': '缺少必要参数：状态和更新人ID为必填项'
        }), 400

    try:
        result = AlgorithmVersionLogic.update_version_status(
            version_id=version_id,
            new_status=status,
            update_by=update_by,
            update_name=update_name
        )

        if result:
            return jsonify({
                'status': 'success',
                'message': '版本状态更新成功'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': '更新版本状态失败'
            }), 500

    except Exception as e:
        current_app.logger.error(f"更新版本状态异常: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'服务器错误: {str(e)}'
        }), 500


@algorithm_bp.route('/algorithms/tags', methods=['GET'])
def get_all_tags():
    """获取所有标签"""
    tags = AlgorithmVersionLogic.get_all_tags()
    return jsonify({
        'status': 'success',
        'data': tags
    })