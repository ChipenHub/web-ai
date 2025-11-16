# app/routes/algorithm_proxy_routes.py
from flask import Blueprint, jsonify, request
from app.algorithms.algorithm_logic import AlgorithmLogic
from app.algorithms.algorithm_version import AlgorithmVersionLogic

algorithm_proxy_bp = Blueprint('algorithm_proxy', __name__)


@algorithm_proxy_bp.route('/algorithms/tags', methods=['GET'])
def get_algorithm_tags():
    """获取算法标签 - 用于前端代理"""
    try:
        tags = AlgorithmVersionLogic.get_all_tags()
        return jsonify({
            'status': 'success',
            'data': tags
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取算法标签失败: {str(e)}'
        }), 500


@algorithm_proxy_bp.route('/algorithms/<int:algorithm_id>/versions', methods=['GET'])
def get_algorithm_versions(algorithm_id):
    """获取算法版本列表 - 用于前端代理"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        name = request.args.get('name', '', type=str)
        status = request.args.get('status', '', type=str)
        
        versions, total = AlgorithmVersionLogic.get_algorithm_versions(
            algorithm_id, name, status, page, page_size
        )
        
        return jsonify({
            'status': 'success',
            'data': {
                'versions': versions,
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取算法版本失败: {str(e)}'
        }), 500


@algorithm_proxy_bp.route('/algorithms/<int:algorithm_id>/versions', methods=['POST'])
def create_algorithm_version(algorithm_id):
    """创建算法版本 - 用于前端代理"""
    data = request.json if request.is_json else request.form

    # 提取参数
    version_name = data.get('version_name')
    description = data.get('version_description', '')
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
        return jsonify({
            'status': 'error',
            'message': f'服务器错误: {str(e)}'
        }), 500


@algorithm_proxy_bp.route('/algorithms/<int:algorithm_id>/versions/<int:version_id>', methods=['GET'])
def get_algorithm_version_detail(algorithm_id, version_id):
    """获取算法版本详情 - 用于前端代理"""
    try:
        version = AlgorithmVersionLogic.get_version_by_id(algorithm_id, version_id)
        if not version:
            return jsonify({
                'status': 'error',
                'message': '算法版本不存在'
            }), 404
            
        return jsonify({
            'status': 'success',
            'data': version
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取算法版本详情失败: {str(e)}'
        }), 500


@algorithm_proxy_bp.route('/algorithms/<int:algorithm_id>/versions/<int:version_id>/status', methods=['PUT'])
def update_algorithm_version_status(algorithm_id, version_id):
    """更新算法版本状态 - 用于前端代理"""
    try:
        data = request.json
        
        status = data.get('status')
        update_by = data.get('update_by', 1)  # 默认用户ID为1
        update_name = data.get('update_name', '当前用户')
        
        if not status:
            return jsonify({
                'status': 'error',
                'message': '缺少必要参数：状态为必填项'
            }), 400
        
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
                'message': '版本状态更新失败'
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'更新版本状态失败: {str(e)}'
        }), 500


@algorithm_proxy_bp.route('/algorithms', methods=['GET'])
def get_algorithms():
    """获取算法列表 - 用于前端代理"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        name = request.args.get('name', '', type=str)
        tag_id = request.args.get('tag_id', '', type=str)
        
        algorithms, total = AlgorithmLogic.get_algorithms(
            name=name, page=page, page_size=page_size, tag_id=tag_id
        )
        
        return jsonify({
            'status': 'success',
            'data': {
                'algorithms': algorithms,
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取算法列表失败: {str(e)}'
        }), 500
