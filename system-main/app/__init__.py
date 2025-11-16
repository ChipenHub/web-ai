from flask import Flask
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    CORS(app)  # 解决前后端跨域

    # 注册蓝图
    from app.routes.user_routes import user_bp
    from app.routes.algorithm_routes import algorithm_bp
    from app.routes.model_routes import model_bp
    from app.routes.tag_routes import tag_bp
    from app.routes.tag_proxy_routes import tag_proxy_bp
    from app.routes.algorithm_proxy_routes import algorithm_proxy_bp

    from app.routes.experiment.experiments import experiment_bp

    from app.routes.dataset.d_routes import dataset_bp
    from app.routes.dataset.dv_routes import dv_bp
    from app.routes.dataset.m_routes import method_bp
    from app.routes.dataset.mv_routes import mv_bp
    from app.routes.dataset.p_routes import processed_bp
    from app.routes.dataset.pv_routes import pv_bp

    app.register_blueprint(user_bp, url_prefix="/api/users")
    app.register_blueprint(algorithm_bp, url_prefix='/api')
    app.register_blueprint(model_bp, url_prefix='/api')
    app.register_blueprint(tag_bp, url_prefix='/api')
    app.register_blueprint(tag_proxy_bp, url_prefix='')  # 不带前缀，用于前端代理
    app.register_blueprint(algorithm_proxy_bp, url_prefix='')  # 不带前缀，用于前端代理

    app.register_blueprint(experiment_bp, url_prefix='/api/experiments')

    app.register_blueprint(dataset_bp, url_prefix="/dataset")
    app.register_blueprint(dv_bp, url_prefix="/dataset/dv")
    app.register_blueprint(method_bp, url_prefix="/dataset/method")
    app.register_blueprint(mv_bp, url_prefix="/dataset/mv")
    app.register_blueprint(processed_bp, url_prefix="/dataset/processed")
    app.register_blueprint(pv_bp, url_prefix="/dataset/pv")

    @app.route("/")
    def index():
        return "Flask API is running!"


    return app
