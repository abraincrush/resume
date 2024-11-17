from flask import Blueprint
from flask_restful import Api

# 定义 resume 蓝图
resume_bp = Blueprint('resume', __name__, url_prefix='/resumes/')
resume_api = Api(resume_bp)

# 导入路由
from . import views
