import os
from flask import request, jsonify, send_from_directory
from flask_restful import Resource
from backend.resume import resume_bp, resume_api
from backend import db
from backend.utils.token import login_required
import PyPDF2
import requests
from .ai_evaluation import evaluate_resume_with_qianwen, screen_resume_with_qianwen, evaluate_resume_with_position
from .resume_extraction import extract_text_from_pdf
from backend.models import db, Position, PositionSkill, Resume
from backend.utils.response import success_response, error_response
from datetime import datetime

# 简历文件夹路径
RESUME_FOLDER = os.path.join(os.path.dirname(__file__), 'resumes')  # 根据项目结构调整路径

def allowed_file(filename):
    """检查文件类型是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'pdf', 'doc', 'docx'}

# 使用常规的路由来定义一些简单的API接口
@resume_bp.route('/')
def index():
    return "resume 蓝图"

@resume_bp.route('/list/', methods=['GET'])
def list_resumes():
    """获取简历列表"""
    try:
        resumes = Resume.query.all()
        result = []
        for resume in resumes:
            result.append({
                'id': resume.id,
                'name': resume.name,
                'file_type': resume.file_type,
                'file_size': resume.file_size,
                'status': resume.status,
                'create_time': resume.create_time.strftime('%Y-%m-%d %H:%M:%S')
            })
        return success_response(data=result)
    except Exception as e:
        return error_response(str(e))

@resume_bp.route('/download/<int:resume_id>/', methods=['GET'])
def download_resume(resume_id):
    """下载简历"""
    try:
        resume = Resume.query.get_or_404(resume_id)
        return send_from_directory(os.path.dirname(resume.file_path), os.path.basename(resume.file_path))
    except Exception as e:
        return error_response(str(e))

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
        uploaded_file = request.files.get('file')
        if not uploaded_file:
            return error_response('未上传简历文件')
        
        if not allowed_file(uploaded_file.filename):
            return error_response('不支持的文件类型')

        try:
            # 确保上传目录存在
            if not os.path.exists(RESUME_FOLDER):
                os.makedirs(RESUME_FOLDER)

            # 保存文件
            file_path = os.path.join(RESUME_FOLDER, uploaded_file.filename)
            uploaded_file.save(file_path)
            
            # 创建数据库记录
            resume = Resume(
                name=uploaded_file.filename,
                file_path=file_path,
                file_type=uploaded_file.filename.rsplit('.', 1)[1].lower(),
                file_size=os.path.getsize(file_path),
                status='pending'
            )
            db.session.add(resume)
            db.session.commit()

            return success_response(
                msg='简历上传成功',
                data={
                    'id': resume.id,
                    'name': resume.name,
                    'file_type': resume.file_type,
                    'file_size': resume.file_size,
                    'status': resume.status,
                    'create_time': resume.create_time.strftime('%Y-%m-%d %H:%M:%S')
                }
            )
        except Exception as e:
            db.session.rollback()
            return error_response(f'文件保存失败: {str(e)}')


# 使用 Flask-RESTful Api 添加资源类路由
resume_api.add_resource(UploadResume, '/upload/')
# 职位相关接口
@resume_bp.route('/positions', methods=['GET'])
@login_required
def get_positions():
    """获取职位列表"""
    try:
        positions = Position.query.all()
        result = []
        for position in positions:
            skills = []
            for skill in position.skills:
                skills.append({
                    'id': skill.id,
                    'name': skill.name,
                    'category': skill.category,
                    'required': skill.required,
                    'level': skill.level,
                    'weight': skill.weight,
                    'description': skill.description
                })
            
            result.append({
                'id': position.id,
                'name': position.name,
                'department': position.department,
                'location': position.location,
                'type': position.type,
                'experience': position.experience,
                'education': position.education,
                'description': position.description,
                'responsibilities': position.responsibilities,
                'skills': skills,
                'createTime': position.create_time.strftime('%Y-%m-%d %H:%M:%S')
            })
        return success_response(data=result)
    except Exception as e:
        return error_response(str(e))

@resume_bp.route('/positions', methods=['POST'])
@login_required
def add_position():
    """添加职位"""
    try:
        data = request.get_json()
        position = Position(
            name=data['name'],
            department=data['department'],
            location=data['location'],
            type=data['type'],
            experience=data['experience'],
            education=data['education'],
            description=data['description'],
            responsibilities=data['responsibilities']
        )
        db.session.add(position)
        
        # 添加技能要求
        for skill_data in data['skills']:
            skill = PositionSkill(
                position=position,
                name=skill_data['name'],
                category=skill_data['category'],
                required=skill_data['required'],
                level=skill_data['level'],
                weight=skill_data['weight'],
                description=skill_data['description']
            )
            db.session.add(skill)
        
        db.session.commit()
        return success_response(message='职位添加成功')
    except Exception as e:
        db.session.rollback()
        return error_response(str(e))

@resume_bp.route('/positions/<int:position_id>', methods=['GET'])
@login_required
def get_position(position_id):
    """获取职位详情"""
    try:
        position = Position.query.get_or_404(position_id)
        skills = []
        for skill in position.skills:
            skills.append({
                'id': skill.id,
                'name': skill.name,
                'category': skill.category,
                'required': skill.required,
                'level': skill.level,
                'weight': skill.weight,
                'description': skill.description
            })
        
        result = {
            'id': position.id,
            'name': position.name,
            'department': position.department,
            'location': position.location,
            'type': position.type,
            'experience': position.experience,
            'education': position.education,
            'description': position.description,
            'responsibilities': position.responsibilities,
            'skills': skills,
            'createTime': position.create_time.strftime('%Y-%m-%d %H:%M:%S')
        }
        return success_response(data=result)
    except Exception as e:
        return error_response(str(e))

@resume_bp.route('/positions/<int:position_id>', methods=['PUT'])
@login_required
def update_position(position_id):
    """更新职位信息"""
    try:
        position = Position.query.get_or_404(position_id)
        data = request.get_json()
        
        # 更新基本信息
        position.name = data['name']
        position.department = data['department']
        position.location = data['location']
        position.type = data['type']
        position.experience = data['experience']
        position.education = data['education']
        position.description = data['description']
        position.responsibilities = data['responsibilities']
        
        # 更新技能要求
        # 先删除原有技能
        PositionSkill.query.filter_by(position_id=position_id).delete()
        
        # 添加新技能
        for skill_data in data['skills']:
            skill = PositionSkill(
                position=position,
                name=skill_data['name'],
                category=skill_data['category'],
                required=skill_data['required'],
                level=skill_data['level'],
                weight=skill_data['weight'],
                description=skill_data['description']
            )
            db.session.add(skill)
        
        db.session.commit()
        return success_response(message='职位更新成功')
    except Exception as e:
        db.session.rollback()
        return error_response(str(e))

@resume_bp.route('/positions/<int:position_id>', methods=['DELETE'])
@login_required
def delete_position(position_id):
    """删除职位"""
    try:
        position = Position.query.get_or_404(position_id)
        # 删除关联的技能要求
        PositionSkill.query.filter_by(position_id=position_id).delete()
        # 删除职位
        db.session.delete(position)
        db.session.commit()
        return success_response(message='职位删除成功')
    except Exception as e:
        db.session.rollback()
        return error_response(str(e))

@resume_bp.route('/screen/', methods=['POST'])
def screen_resume():
    """初筛简历"""
    try:
        data = request.get_json()
        resume_id = data.get('resumeId')
        requirements = data.get('requirements')

        if not resume_id or not requirements:
            return error_response('缺少必要参数')

        # 获取简历
        resume = Resume.query.get_or_404(resume_id)
        
        # 提取简历文本
        resume_text = extract_text_from_pdf(resume.file_path)
        if not resume_text:
            return error_response('简历文本提取失败')

        # 调用专门的初筛函数
        result = screen_resume_with_qianwen(resume_text, requirements)
        
        # 解析响应
        if not result:
            return error_response('模型调用失败')
            
        # 确保返回的是字典格式
        if not isinstance(result, dict):
            print("无效的响应格式:", result)
            return error_response('无效的响应格式')
            
        # 构造返回数据
        response_data = {
            'passed': result.get('passed', False),
            'education_match': result.get('education_match', False),
            'experience_match': result.get('experience_match', False),
            'custom_requirements_match': result.get('custom_requirements_match', []),
            'overall_reason': result.get('overall_reason', '')
        }
            
        return success_response(data=response_data)
            
    except Exception as e:
        print('初筛过程错误:', str(e))
        return error_response(str(e))

@resume_bp.route('/save_screening_result/', methods=['POST'])
def save_screening_result():
    """保存初筛结果"""
    try:
        data = request.get_json()
        resume_id = data.get('resume_id')
        screening_result = data.get('screening_result')

        if not resume_id or not screening_result:
            return error_response('缺少必要参数')

        # 获取简历
        resume = Resume.query.get_or_404(resume_id)
        
        # 更新简历状态和初筛结果
        resume.status = 'passed' if screening_result.get('passed') else 'failed'
        resume.screening_time = datetime.now()
        resume.screening_result = screening_result
        
        # 保存到数据库
        db.session.commit()
        
        return success_response(
            msg='初筛结果保存成功',
            data={
                'id': resume.id,
                'name': resume.name,
                'status': resume.status,
                'screening_time': resume.screening_time.strftime('%Y-%m-%d %H:%M:%S'),
                'screening_result': resume.screening_result
            }
        )
    except Exception as e:
        db.session.rollback()
        print('保存初筛结果失败:', str(e))
        return error_response(f'保存失败: {str(e)}')

@resume_bp.route('/evaluate_with_position/', methods=['POST'])
def evaluate_with_position():
    """根据职位模板评估简历"""
    try:
        data = request.get_json()
        resume_id = data.get('resumeId')
        position_id = data.get('positionId')

        print(f"收到评估请求: resumeId={resume_id}, positionId={position_id}")

        if not resume_id or not position_id:
            return error_response('缺少必要参数')

        # 获取简历
        resume = Resume.query.get_or_404(resume_id)
        print(f"找到简历: {resume.name}")
        
        # 获取职位模板
        position = Position.query.get_or_404(position_id)
        print(f"找到职位模板: {position.name}")
        
        # 提取简历文本
        print(f"开始提取简历文本，文件路径: {resume.file_path}")
        resume_text = extract_text_from_pdf(resume.file_path)
        if not resume_text:
            print("简历文本提取失败")
            return error_response('简历文本提取失败')
            
        print(f"简历文本提取成功，长度: {len(resume_text)}")
            
        # 构建职位信息
        position_data = {
            'id': position.id,
            'name': position.name,
            'type': position.type,
            'education': position.education,
            'description': position.description,
            'skills': []
        }
        
        # 获取职位技能要求
        for skill in position.skills:
            position_data['skills'].append({
                'id': skill.id,
                'name': skill.name,
                'level': skill.level,
                'required': True  # 默认所有技能都是必需的
            })

        print(f"职位信息构建完成，包含 {len(position_data['skills'])} 项技能要求")

        # 调用评估函数
        print("开始调用AI评估函数...")
        result = evaluate_resume_with_position(resume_text, position_data)
        
        # 解析响应
        if not result:
            print("模型调用失败，返回为空")
            return error_response('模型调用失败，请稍后重试')
            
        # 确保返回的是字典格式
        if not isinstance(result, dict):
            print(f"无效的响应格式: {type(result)}")
            return error_response('无效的响应格式')
            
        print("评估成功，构建响应数据")
        
        # 构造返回数据
        response_data = {
            'resume': {
                'id': resume.id,
                'name': resume.name
            },
            'position': {
                'id': position.id,
                'name': position.name
            },
            'evaluation_result': result,
            'evaluation_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
            
        return success_response(data=response_data)
            
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print('评估过程错误:', str(e))
        print('错误堆栈:', error_trace)
        return error_response(f'评估失败: {str(e)}')

