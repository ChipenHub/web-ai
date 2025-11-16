# app/routes/tag_routes.py
from flask import Blueprint, request, jsonify
from app.algorithms.tag_logic import TagLogic

tag_bp = Blueprint('tags', __name__)


@tag_bp.route('/tags', methods=['GET'])
def get_all_tags():
    """获取所有标签"""
    try:
        tags = TagLogic.get_all_tags()
        return jsonify({
            'status': 'success',
            'data': tags
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取标签失败: {str(e)}'
        }), 500


@tag_bp.route('/tags', methods=['POST'])
def create_tag():
    """创建新标签"""
    try:
        data = request.get_json()
        if not data or 'name' not in data:
            return jsonify({
                'status': 'error',
                'message': '标签名称不能为空'
            }), 400
        
        tag_name = data['name'].strip()
        if not tag_name:
            return jsonify({
                'status': 'error',
                'message': '标签名称不能为空'
            }), 400
        
        # 创建标签
        tag = TagLogic.create_tag(tag_name)
        if tag:
            return jsonify({
                'status': 'success',
                'data': tag,
                'message': '标签创建成功'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': '标签创建失败'
            }), 500
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'创建标签失败: {str(e)}'
        }), 500


@tag_bp.route('/tags/<int:tag_id>', methods=['DELETE'])
def delete_tag(tag_id):
    """删除标签"""
    try:
        success = TagLogic.delete_tag(tag_id)
        if success:
            return jsonify({
                'status': 'success',
                'message': '标签删除成功'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': '标签正在被使用，无法删除'
            }), 400
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'删除标签失败: {str(e)}'
        }), 500
