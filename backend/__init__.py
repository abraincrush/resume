from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import config

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_object(config)
    db.init_app(app)   #初始化db,先声明:db = SQLAlchemy
    
    app.json.ensure_ascii = False
    app.config['RESTFUL_JSON'] = {'ensure_ascii': False}
    
    from backend.user import user_bp
    app.register_blueprint(user_bp)

    from backend.resume import resume_bp
    app.register_blueprint(resume_bp)

    from backend.position import position
    app.register_blueprint(position)

    return app




