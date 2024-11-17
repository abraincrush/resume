from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import config_map

db = SQLAlchemy()

def create_app(config_name):
    app = Flask(__name__)
    Config = config_map.get(config_name)
    app.config.from_object(Config)
    db.init_app(app)   #初始化db,先声明:db = SQLAlchemy
    
    app.json.ensure_ascii = False
    app.config['RESTFUL_JSON'] = {'ensure_ascii': False}
    
    from project.user import user_bp
    app.register_blueprint(user_bp)

    from project.resume import resume_bp
    app.register_blueprint(resume_bp)

    return app




