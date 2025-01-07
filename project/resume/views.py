import os
from flask import request, jsonify, send_from_directory
from flask_restful import Resource
from project.resume import resume_bp, resume_api
from project import db
from project.utils.token import login_required
import PyPDF2
import requests
from .ai_evaluation import evaluate_resume_with_qianwen
from .resume_extraction import extract_text_from_pdf

# 简历文件夹路径
RESUME_FOLDER = os.path.join(os.path.dirname(__file__), 'resumes')  # 根据项目结构调整路径

# 使用常规的路由来定义一些简单的API接口
@resume_bp.route('/')
def index():
    return "resume 蓝图"

@resume_bp.route('/list-resumes/', methods=['GET'])
def list_resumes():
    try:
        resume_files = os.listdir(RESUME_FOLDER)
        resume_list = [{"name": file, "path": f"/resumes/{file}"} for file in resume_files]
        return jsonify({'status': 200, 'resumes': resume_list})
    except FileNotFoundError:
        return jsonify({'status': 404, 'msg': '简历文件夹未找到'})

@resume_bp.route('/<filename>/', methods=['GET'])
def download_resume(filename):
    return send_from_directory(RESUME_FOLDER, filename)

# 创建一个路由来上传简历并进行评估
@resume_bp.route('/evaluate/', methods=['POST'])
def evaluate_resume():
    # 从前端获取简历名称
    data = request.get_json()
    resume_name = data.get('resumeName')

    if not resume_name:
        return jsonify({'status': 400, 'msg': '未提供简历名称'})

    # 构建简历的文件路径
    file_path = os.path.join(RESUME_FOLDER, resume_name)

    # 检查简历文件是否存在
    if not os.path.exists(file_path):
        return jsonify({'status': 404, 'msg': '简历文件未找到'})

    # 提取简历内容
    resume_text = extract_text_from_pdf(file_path)

    if not resume_text:
        return jsonify({'status': 500, 'msg': '简历提取失败'})

    # 使用千问 Plus 进行评估
    evaluation_result = evaluate_resume_with_qianwen(resume_text)

    return jsonify({'status': 200, 'evaluation': evaluation_result})


# 使用 Flask-RESTful Resource 来处理更复杂的逻辑
class UploadResume(Resource):
    def post(self):
        # 获取上传的文件
        uploaded_file = request.files.get('resume')
        if not uploaded_file:
            return {'status': 400, 'msg': '未上传简历文件'}
        
        # 保存文件
        file_path = os.path.join(RESUME_FOLDER, uploaded_file.filename)
        try:
            uploaded_file.save(file_path)
            return {'status': 200, 'msg': '简历上传成功', 'file': uploaded_file.filename}
        except Exception as e:
            return {'status': 500, 'msg': f'文件保存失败: {str(e)}'}


# 使用 Flask-RESTful Api 添加资源类路由
resume_api.add_resource(UploadResume, '/upload-resume/')
