from flask import Blueprint, request, jsonify
from app.dataset.m_service import (
    get_method_page,
    add_method_with_version,
    list_method_tree
)
import json

method_bp = Blueprint('method', __name__)

# ------ 分页 ------
@method_bp.route('/page', methods=['GET'])
def page():
    name  = request.args.get('name') or None
    current = int(request.args.get('current', 1))
    size    = int(request.args.get('size', 10))
    data = get_method_page(name=name, page=current, size=size)
    return jsonify({'code': 0, 'data': data})

# ------ 新增（含版本 + 文件） ------
@method_bp.route('/add', methods=['POST'])
def add():
    try:
        m_name         = request.form['m_name']
        m_description  = request.form['m_description']
        owner_type     = request.form['owner_type']
        owner_id       = int(request.form['owner_id'])
        mv_name        = request.form['mv_name']
        mv_description = request.form['mv_description']
        mv_params      = request.form.get('mv_params') or '{}'   # <-- 新增
        file           = request.files['file']
        create_by      = 1
        create_name    = 'admin'

        rv = add_method_with_version(
            m_name, m_description, owner_type, owner_id,
            mv_name, mv_description, file,
            mv_params=json.loads(mv_params), create_by=create_by, create_name=create_name
        )
        return jsonify({'code': 0, 'data': rv, 'msg': 'success'})
    except Exception as e:
        return jsonify({'code': 500, 'msg': str(e)}), 500

@method_bp.get('/tree')
def method_tree():
    try:
        return jsonify(list_method_tree())
    except Exception as e:
        return jsonify({"error": "内部错误"}), 500