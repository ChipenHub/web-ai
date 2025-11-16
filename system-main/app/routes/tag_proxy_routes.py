# app/routes/tag_proxy_routes.py
from flask import Blueprint, jsonify, request
from app.algorithms.tag_logic import TagLogic

tag_proxy_bp = Blueprint('tag_proxy', __name__)


@tag_proxy_bp.route('/tags', methods=['GET'])
def get_all_tags():
    """获取所有标签 - 用于前端代理"""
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


@tag_proxy_bp.route('/tags', methods=['POST'])
def create_tag():
    """创建新标签 - 用于前端代理"""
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
