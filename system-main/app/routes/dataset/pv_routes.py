from flask import Blueprint, request, jsonify
from app.dataset.pv_service import *

pv_bp = Blueprint('pv',  __name__)

@pv_bp.get("/page")
def page():
    processed_id = request.args.get("processedId", type=int)
    name = request.args.get("name", "")
    page = int(request.args.get("current", 1))
    size = int(request.args.get("pageSize", 10))
    return jsonify(get_page(processed_id, name, page, size))

@pv_bp.get("/detail/<int:_id>")
def detail(_id):
    return jsonify(get_detail(_id))

@pv_bp.post("/run")
def run_pipeline():
    data = request.get_json(force=True)
    return jsonify(run_process_pipeline(data))


@pv_bp.get("/related/<int:processed_id>")
def get_related(processed_id):
    """
    接口：根据处理记录ID查询关联的数据集列表
    URL: /api/pv/related/<processed_id>
    """
    try:
        # 调用服务层处理业务逻辑
        success, result = get_related_datasets(processed_id)

        if success:
            msg = "查询成功" if result else "无关联数据集"
            return jsonify({
                "code": 200,
                "data": result,
                "msg": msg
            })
        else:
            # 服务层返回失败信息
            return jsonify({
                "code": 500,
                "data": [],
                "msg": result
            })
    except Exception as e:
        logger.error(f"接口异常: {str(e)}", exc_info=True)
        return jsonify({
            "code": 500,
            "data": [],
            "msg": "服务器内部错误"
        })

@pv_bp.post("/createDataset")
def create_dataset():
    """创建数据集版本接口"""
    try:
        # 1. 接收前端请求体数据（JSON格式）
        request_data = request.get_json()
        if not request_data:
            return jsonify(success=False, message="请求体不能为空", code=400)

        # 2. 调用Service层核心逻辑
        result = create_dataset_version(request_data)

        # 3. 返回成功响应
        return jsonify(
            success=True,
            message="数据集版本创建成功",
            data={"version_id": result},
            code=200
        )

    except ValueError as e:
        # 捕获参数缺失/格式错误
        return jsonify(success=False, message=str(e), code=400)
    except FileNotFoundError as e:
        # 捕获文件不存在错误
        return jsonify(success=False, message=str(e), code=404)
    except Exception as e:
        # 捕获其他未知错误
        return jsonify(success=False, message=f"创建失败：{str(e)}", code=500)
