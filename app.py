from backend import create_app, db
from flask_migrate import Migrate
from flask_cors import CORS
from flask import jsonify, request, make_response
from sqlalchemy import inspect
from backend.models import Resume, Position
import json
from datetime import datetime
import uuid
import os

# 创建应用实例
app = create_app()

# 配置跨域
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:8080", "http://localhost:8081", "http://127.0.0.1:8081"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "token", "X-Requested-With"],
        "expose_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True
    }
})

# 初始化数据库迁移
migrate = Migrate(app, db)

# 模拟数据存储
events = []

def check_and_add_analysis_column():
    inspector = inspect(db.engine)
    columns = [column['name'] for column in inspector.get_columns('t_resumes')]
    
    if 'analysis' not in columns:
        print("Adding 'analysis' column to t_resumes table...")
        with app.app_context():
            with db.engine.connect() as conn:
                # SQLite 的 JSON 类型语法可能不同
                conn.execute(db.text('ALTER TABLE t_resumes ADD COLUMN analysis TEXT'))
                conn.commit()
        print("Column 'analysis' added successfully")
    else:
        print("Column 'analysis' already exists")

    # 检查并添加评估相关列
    if 'evaluation' not in columns:
        print("Adding 'evaluation' column to t_resumes table...")
        with app.app_context():
            with db.engine.connect() as conn:
                conn.execute(db.text('ALTER TABLE t_resumes ADD COLUMN evaluation TEXT'))
                conn.commit()
        print("Column 'evaluation' added successfully")
    else:
        print("Column 'evaluation' already exists")
    
    if 'evaluation_date' not in columns:
        print("Adding 'evaluation_date' column to t_resumes table...")
        with app.app_context():
            with db.engine.connect() as conn:
                conn.execute(db.text('ALTER TABLE t_resumes ADD COLUMN evaluation_date DATETIME'))
                conn.commit()
        print("Column 'evaluation_date' added successfully")
    else:
        print("Column 'evaluation_date' already exists")
    
    if 'evaluation_status' not in columns:
        print("Adding 'evaluation_status' column to t_resumes table...")
        with app.app_context():
            with db.engine.connect() as conn:
                conn.execute(db.text('ALTER TABLE t_resumes ADD COLUMN evaluation_status VARCHAR(20)'))
                conn.commit()
        print("Column 'evaluation_status' added successfully")
    else:
        print("Column 'evaluation_status' already exists")

# 在应用启动时检查
with app.app_context():
    check_and_add_analysis_column()

@app.route('/resume/save-analysis', methods=['POST'])
def save_resume_analysis():
    try:
        data = request.get_json()
        print('收到的数据:', data)
        resume_id = data.get('resumeId')
        analysis = data.get('analysis')
        
        # 从数据库获取简历
        resume = Resume.query.get(resume_id)
        if not resume:
            print(f'未找到ID为{resume_id}的简历')
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
        
        # 添加日志查看分析结果
        print('要保存的分析结果:', analysis)
        
        # 确保分析结果是 JSON 字符串
        if isinstance(analysis, dict):
            analysis = json.dumps(analysis, ensure_ascii=False)
        
        # 更新分析结果
        resume.analysis = analysis
        db.session.commit()
        
        return jsonify({
            'status': 200,
            'msg': '分析结果保存成功',
            'data': resume.to_dict()  # 返回更新后的简历数据
        })
    except Exception as e:
        db.session.rollback()
        print('保存失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'保存失败: {str(e)}'
        })

@app.route('/resume/fix-data', methods=['GET'])
def fix_resume_data():
    try:
        resumes = Resume.query.all()
        for resume in resumes:
            if resume.analysis and not isinstance(resume.analysis, str):
                resume.analysis = json.dumps(resume.analysis, ensure_ascii=False)
        db.session.commit()
        return jsonify({
            'status': 200,
            'msg': '数据修复完成'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 500,
            'msg': f'修复失败: {str(e)}'
        })

@app.route('/resume/add-to-screening', methods=['POST'])
def add_to_screening():
    try:
        data = request.get_json()
        resume_id = data.get('resumeId')
        
        # 从数据库获取简历
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
        
        # 更新简历状态为待筛选
        resume.status = 'screening'
        db.session.commit()
        
        return jsonify({
            'status': 200,
            'msg': '已加入初筛队列',
            'data': resume.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        print('加入初筛失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'操作失败: {str(e)}'
        })

@app.route('/resume/screening-result', methods=['POST'])
def update_screening_result():
    try:
        data = request.get_json()
        resume_id = data.get('resumeId')
        result = data.get('result')  # passed 或 failed
        
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
        
        resume.status = result
        db.session.commit()
        
        return jsonify({
            'status': 200,
            'msg': '状态更新成功',
            'data': resume.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 500,
            'msg': f'更新失败: {str(e)}'
        })

@app.route('/positions/<int:id>', methods=['DELETE'])
def delete_position(id):
    try:
        position = Position.query.get(id)
        if not position:
            return jsonify({
                'code': 404,
                'message': '职位不存在'
            }), 404
            
        db.session.delete(position)
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': '删除成功'
        })
    except Exception as e:
        db.session.rollback()
        print('删除职位失败:', str(e))
        return jsonify({
            'code': 500,
            'message': f'删除失败: {str(e)}'
        }), 500

@app.route('/schedule/events', methods=['GET'])
def get_events():
    return jsonify({
        'status': 200,
        'data': events
    })

@app.route('/schedule/events', methods=['POST'])
def create_event():
    event = request.json
    event['id'] = str(uuid.uuid4())
    events.append(event)
    return jsonify({
        'status': 200,
        'data': event
    })

@app.route('/schedule/events/<event_id>', methods=['PUT'])
def update_event(event_id):
    event = request.json
    for i, e in enumerate(events):
        if e['id'] == event_id:
            events[i] = {**e, **event}
            return jsonify({
                'status': 200,
                'data': events[i]
            })
    return jsonify({
        'status': 404,
        'message': 'Event not found'
    }), 404

@app.route('/schedule/events/<event_id>', methods=['DELETE'])
def delete_event(event_id):
    for i, event in enumerate(events):
        if event['id'] == event_id:
            del events[i]
            return jsonify({
                'status': 200,
                'message': 'Event deleted successfully'
            })
    return jsonify({
        'status': 404,
        'message': 'Event not found'
    }), 404

@app.route('/resume/save-evaluation', methods=['POST'])
def save_evaluation():
    try:
        data = request.get_json()
        resume_id = data.get('resumeId')
        evaluation = data.get('evaluation')
        
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
        
        # 构建评估数据结构
        evaluation_data = {
            'totalMatch': evaluation.get('totalMatch', 0),  # 总体匹配度
            'educationEvaluation': {  # 教育背景评估
                'status': evaluation.get('educationStatus', ''),
                'details': evaluation.get('educationDetails', '')
            },
            'skillsEvaluation': evaluation.get('skillsEvaluation', []),  # 技能评估列表
            'evaluationDate': datetime.now().isoformat()  # 评估时间
        }
        
        # 将评估结果转换为 JSON 字符串并保存
        resume.evaluation = json.dumps(evaluation_data, ensure_ascii=False)
        resume.evaluation_date = datetime.now()
        resume.evaluation_status = 'completed'
        
        db.session.commit()
        
        return jsonify({
            'status': 200,
            'msg': '评估结果保存成功',
            'data': resume.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        print('保存评估结果失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'保存失败: {str(e)}'
        })

@app.route('/resume/evaluation/<int:resume_id>', methods=['GET'])
def get_evaluation(resume_id):
    try:
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
            
        if not resume.evaluation:
            return jsonify({
                'status': 404,
                'msg': '暂无评估结果'
            })
            
        evaluation_data = json.loads(resume.evaluation)
        
        return jsonify({
            'status': 200,
            'msg': '获取成功',
            'data': evaluation_data
        })
    except Exception as e:
        print('获取评估结果失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'获取失败: {str(e)}'
        })

@app.route('/resume/<int:resume_id>', methods=['DELETE'])
def delete_resume(resume_id):
    try:
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
            
        # 删除文件
        if resume.file_path and os.path.exists(resume.file_path):
            os.remove(resume.file_path)
            
        # 从数据库中删除记录
        db.session.delete(resume)
        db.session.commit()
        
        return jsonify({
            'status': 200,
            'msg': '删除成功'
        })
    except Exception as e:
        db.session.rollback()
        print('删除简历失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'删除失败: {str(e)}'
        })

@app.route('/resume/<int:resume_id>/status', methods=['PUT'])
def update_resume_status(resume_id):
    try:
        data = request.get_json()
        new_status = data.get('status')
        screening_result = data.get('screeningResult')  # 获取初筛结果
        
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
            
        resume.status = new_status
        
        # 如果有初筛结果，保存它
        if screening_result:
            resume.screening_result = screening_result
            resume.screening_time = datetime.now()
        
        db.session.commit()
        
        return jsonify({
            'status': 200,
            'msg': '状态更新成功',
            'data': resume.to_dict()  # 返回更新后的简历数据
        })
    except Exception as e:
        db.session.rollback()
        print('更新状态失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'更新失败: {str(e)}'
        })

@app.route('/resume/screen/', methods=['POST'])
def screen_resume():
    try:
        data = request.get_json()
        resume_id = data.get('resumeId')
        requirements = data.get('requirements', {})
        
        # 获取简历内容
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
            
        # 调用模型进行初筛
        response = call_screening_model(resume.content, requirements)
        
        return jsonify({
            'status': 200,
            'msg': '初筛成功',
            'output': response  # 直接返回模型的输出
        })
    except Exception as e:
        print('初筛失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'初筛失败: {str(e)}'
        })

@app.route('/resume/save-evaluation-file', methods=['POST'])
def save_evaluation_file():
    """将评估结果保存到本地文件"""
    try:
        data = request.get_json()
        resume_id = data.get('resumeId')
        template_ids = data.get('templateIds', [])
        evaluation_result = data.get('evaluationResult')
        
        if not resume_id or not evaluation_result:
            return jsonify({
                'status': 400,
                'msg': '缺少必要参数'
            })
        
        # 创建存储目录
        evaluations_dir = os.path.join(os.path.dirname(__file__), 'evaluations')
        if not os.path.exists(evaluations_dir):
            os.makedirs(evaluations_dir)
        
        # 生成文件名
        template_ids_str = '_'.join(map(str, sorted(template_ids)))
        filename = f"{resume_id}_{template_ids_str}.json"
        filepath = os.path.join(evaluations_dir, filename)
        
        # 保存评估结果
        evaluation_data = {
            'resumeId': resume_id,
            'templateIds': template_ids,
            'evaluationResult': evaluation_result,
            'evaluationTime': datetime.now().isoformat(),
            'version': '1.0'
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(evaluation_data, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'status': 200,
            'msg': '评估结果保存成功',
            'data': {
                'filename': filename,
                'path': filepath
            }
        })
    except Exception as e:
        print('保存评估结果失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'保存失败: {str(e)}'
        })

@app.route('/resume/get-evaluation-file/<int:resume_id>', methods=['GET'])
def get_evaluation_file(resume_id):
    """获取保存的评估结果"""
    try:
        template_ids = request.args.get('templateIds', '')
        
        # 构建文件路径
        evaluations_dir = os.path.join(os.path.dirname(__file__), 'evaluations')
        
        if template_ids:
            # 如果指定了模板ID，查找特定文件
            # 处理字符串格式的模板ID列表
            if ',' in template_ids:
                template_ids_list = [int(x.strip()) for x in template_ids.split(',')]
            else:
                template_ids_list = [int(template_ids)]
            
            template_ids_str = '_'.join(map(str, sorted(template_ids_list)))
            filename = f"{resume_id}_{template_ids_str}.json"
            filepath = os.path.join(evaluations_dir, filename)
            
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return jsonify({
                    'status': 200,
                    'msg': '获取成功',
                    'data': data
                })
        else:
            # 如果没有指定模板ID，查找该简历的所有评估结果
            results = []
            if os.path.exists(evaluations_dir):
                for filename in os.listdir(evaluations_dir):
                    if filename.startswith(f"{resume_id}_") and filename.endswith('.json'):
                        filepath = os.path.join(evaluations_dir, filename)
                        try:
                            with open(filepath, 'r', encoding='utf-8') as f:
                                data = json.load(f)
                                results.append(data)
                        except Exception as e:
                            print(f"读取文件 {filename} 失败: {str(e)}")
            
            if results:
                return jsonify({
                    'status': 200,
                    'msg': '获取成功',
                    'data': results
                })
        
        return jsonify({
            'status': 404,
            'msg': '未找到评估结果'
        })
    except Exception as e:
        print('获取评估结果失败:', str(e))
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 500,
            'msg': f'获取失败: {str(e)}'
        })

@app.route('/resume/check-evaluation-exists/<int:resume_id>', methods=['GET'])
def check_evaluation_exists(resume_id):
    """检查是否存在评估结果"""
    try:
        evaluations_dir = os.path.join(os.path.dirname(__file__), 'evaluations')
        exists = False
        evaluation_files = []
        
        if os.path.exists(evaluations_dir):
            for filename in os.listdir(evaluations_dir):
                if filename.startswith(f"{resume_id}_") and filename.endswith('.json'):
                    exists = True
                    evaluation_files.append(filename)
        
        return jsonify({
            'status': 200,
            'msg': '检查完成',
            'data': {
                'exists': exists,
                'files': evaluation_files
            }
        })
    except Exception as e:
        print('检查评估结果失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'检查失败: {str(e)}'
        })

@app.route('/interview/questions/<int:candidate_id>', methods=['GET'])
def get_interview_questions(candidate_id):
    """获取候选人已保存的面试问题"""
    try:
        # 查找存储目录
        interview_dir = os.path.join(os.path.dirname(__file__), 'interview_questions')
        if not os.path.exists(interview_dir):
            return jsonify({
                'status': 404,
                'msg': '未找到面试问题',
                'data': None
            })
        
        # 查找该候选人的最新问题文件
        candidate_files = []
        for filename in os.listdir(interview_dir):
            if filename.startswith(f"{candidate_id}_") and filename.endswith('.json'):
                candidate_files.append(filename)
        
        if not candidate_files:
            return jsonify({
                'status': 404,
                'msg': '未找到该候选人的面试问题',
                'data': None
            })
        
        # 获取最新的文件（按时间戳排序）
        candidate_files.sort(reverse=True)
        latest_file = candidate_files[0]
        filepath = os.path.join(interview_dir, latest_file)
        
        # 读取文件内容
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return jsonify({
            'status': 200,
            'msg': '获取成功',
            'data': data
        })
        
    except Exception as e:
        print('获取面试问题失败:', str(e))
        return jsonify({
            'status': 500,
            'msg': f'获取失败: {str(e)}'
        })

@app.route('/interview/generate-questions', methods=['POST'])
def generate_interview_questions():
    """根据评估结果生成面试问题"""
    try:
        data = request.get_json()
        candidate_id = data.get('candidateId')
        candidate_name = data.get('candidateName')
        position = data.get('position')
        round_type = data.get('round', '初试')
        evaluation_result = data.get('evaluationResult', {})
        
        # 检查是否已包含问题（直接保存的情况）
        if 'questions' in data and data['questions']:
            # 直接保存已有的问题
            questions_data = {'questions': data['questions']}
            save_interview_questions(candidate_id, candidate_name, position, questions_data)
            return jsonify({
                'status': 200,
                'msg': '保存成功',
                'data': questions_data
            })
        
        if not candidate_id or not evaluation_result:
            return jsonify({
                'status': 400,
                'msg': '缺少必要参数'
            })
        
        # 构建prompt
        prompt = f"""
        请根据以下候选人信息和评估结果，生成定制化的面试问题。

        候选人信息：
        - 姓名：{candidate_name}
        - 应聘职位：{position}
        - 面试轮次：{round_type}
        - 综合评分：{evaluation_result.get('overall_match_score', 0)}/100

        技能评估：
        """
        
        # 添加技能评估信息
        skills_evaluation = evaluation_result.get('skills_evaluation', [])
        for skill in skills_evaluation:
            prompt += f"\n- {skill['skill_name']}：{skill['actual_level']}（期望：{skill['expected_level']}，得分：{skill['score']}/5）- {skill['comments']}"
        
        # 添加优势和劣势
        prompt += f"\n\n优势：\n"
        for strength in evaluation_result.get('strengths', []):
            prompt += f"- {strength}\n"
            
        prompt += f"\n劣势：\n"
        for weakness in evaluation_result.get('weaknesses', []):
            prompt += f"- {weakness}\n"
        
        # 添加工作经验
        work_experiences = evaluation_result.get('work_experiences', [])
        if work_experiences:
            prompt += f"\n\n工作经验：\n"
            for exp in work_experiences:
                prompt += f"- {exp['company']} - {exp['position']}：{exp['description']}\n"
        
        # 添加面试建议
        interview_suggestions = evaluation_result.get('interview_suggestions', [])
        if interview_suggestions:
            prompt += f"\n\n之前的面试建议：\n"
            for suggestion in interview_suggestions:
                prompt += f"- {suggestion}\n"
        
        prompt += f"""
        
        请生成8-10个针对性的面试问题，要求：
        1. 根据候选人的技能短板设计考察问题（至少3个）
        2. 根据候选人的优势设计深入探讨的问题（至少2个）
        3. 根据工作经验设计项目相关问题（至少2个）
        4. 包含技术问题、行为问题和情景问题
        5. 每个问题要明确评估要点和期望的回答方向
        6. 针对技能得分低于4分的技能，必须设计专门的考察问题

        请严格按照以下JSON格式返回，不要添加任何其他内容：
        {{
            "questions": [
                {{
                    "question": "具体的面试问题",
                    "type": "技术问题/行为问题/情景问题",
                    "difficulty": "简单/中等/困难",
                    "evaluation_points": "考察要点说明",
                    "expected_answer": "期望的回答方向",
                    "related_skill": "相关技能名称（如果适用）",
                    "follow_up": "可能的追问问题"
                }}
            ]
        }}
        """
        
        # 调用千问API生成问题
        try:
            import dashscope
            
            # 设置API密钥
            api_key = "sk-54c8610f65fa41c4b9ffd4787455f89e"
            
            # 组装messages
            messages = [
                {
                    'role': 'system',
                    'content': '你是一个资深面试官，请严格按照要求的JSON格式回答，不要添加任何其他内容。'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ]
            
            print("正在调用千问API生成面试问题...")
            # 调用千问Plus API
            response = dashscope.Generation.call(
                api_key=api_key,
                model="qwen-plus",
                messages=messages,
                result_format='message',
                temperature=0.7,  # 稍高的温度以获得更多样化的问题
                top_p=0.8,
                max_tokens=2000
            )
            
            if response.status_code == 200:
                if hasattr(response, 'output') and response.output:
                    if 'choices' in response.output and response.output['choices']:
                        first_choice = response.output['choices'][0]
                        if 'message' in first_choice and 'content' in first_choice['message']:
                            try:
                                content = first_choice['message']['content'].strip()
                                result = json.loads(content)
                                
                                # 保存生成的问题到文件
                                save_interview_questions(candidate_id, candidate_name, position, result)
                                
                                return jsonify({
                                    'status': 200,
                                    'msg': '生成成功',
                                    'data': result
                                })
                            except json.JSONDecodeError as e:
                                print("JSON解析失败:", e)
                                print("原始文本:", content)
                                # 尝试提取JSON部分
                                import re
                                json_match = re.search(r'\{[\s\S]*\}', content)
                                if json_match:
                                    try:
                                        result = json.loads(json_match.group())
                                        save_interview_questions(candidate_id, candidate_name, position, result)
                                        return jsonify({
                                            'status': 200,
                                            'msg': '生成成功',
                                            'data': result
                                        })
                                    except:
                                        pass
            
            print("千问API调用失败，使用默认问题")
            
        except Exception as model_error:
            print('调用千问模型失败:', str(model_error))
            import traceback
            traceback.print_exc()
        
        # 如果API调用失败，返回基于评估结果的默认问题
        default_questions = generate_default_interview_questions(
            candidate_name, position, round_type, evaluation_result, skills_evaluation
        )
        
        # 保存默认问题
        save_interview_questions(candidate_id, candidate_name, position, default_questions)
        
        return jsonify({
            'status': 200,
            'msg': '生成成功',
            'data': default_questions
        })
            
    except Exception as e:
        print('生成面试问题失败:', str(e))
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 500,
            'msg': f'生成失败: {str(e)}'
        })

def generate_default_interview_questions(candidate_name, position, round_type, evaluation_result, skills_evaluation):
    """生成默认的面试问题"""
    questions = []
    
    # 基础问题
    questions.extend([
        {
            "question": f"请详细介绍你在{position}方面的项目经验，特别是你认为最有挑战性的项目。",
            "type": "技术问题",
            "difficulty": "中等",
            "evaluation_points": "考察项目经验的真实性和技术深度",
            "expected_answer": "能够清晰描述项目背景、技术架构、个人贡献和遇到的挑战",
            "follow_up": "在这个项目中，你是如何解决遇到的技术难题的？"
        },
        {
            "question": "你如何看待技术选型？请举例说明你的决策过程。",
            "type": "技术问题",
            "difficulty": "中等",
            "evaluation_points": "考察技术决策能力和全局思维",
            "expected_answer": "能够从多个维度（性能、可维护性、团队技术栈等）考虑技术选型",
            "follow_up": "有没有技术选型失误的经历？如何补救的？"
        },
        {
            "question": "描述一个你主导或参与的技术改进项目，包括背景、过程和结果。",
            "type": "行为问题",
            "difficulty": "中等",
            "evaluation_points": "考察主动性、技术影响力和推动能力",
            "expected_answer": "能够说明改进的必要性、方案设计、推进过程和最终效果",
            "follow_up": "在推进过程中遇到了哪些阻力？如何克服的？"
        }
    ])
    
    # 根据技能评估添加针对性问题
    if skills_evaluation:
        # 找出得分较低的技能（小于4分）
        low_score_skills = [skill for skill in skills_evaluation if skill['score'] < 4]
        for skill in low_score_skills[:3]:  # 最多取3个
            questions.append({
                "question": f"请详细说明你在{skill['skill_name']}方面的经验和理解，包括实际应用场景。",
                "type": "技术问题",
                "difficulty": "中等",
                "evaluation_points": f"重点考察{skill['skill_name']}的掌握程度，验证是否达到职位要求",
                "expected_answer": f"能够展示对{skill['skill_name']}的基本理解和实践经验",
                "related_skill": skill['skill_name'],
                "follow_up": f"你认为在{skill['skill_name']}方面，初级和高级工程师的主要区别是什么？"
            })
    
    # 根据优势添加深入问题
    strengths = evaluation_result.get('strengths', [])
    if strengths:
        questions.append({
            "question": f"评估显示你在{strengths[0]}方面表现突出，能分享一个体现这一优势的具体案例吗？",
            "type": "行为问题",
            "difficulty": "中等",
            "evaluation_points": "验证优势的真实性，了解候选人的自我认知",
            "expected_answer": "能够用具体案例证明自己的优势，展现深度思考",
            "follow_up": "你是如何培养和保持这个优势的？"
        })
    
    # 情景问题
    questions.extend([
        {
            "question": "如果让你设计一个高并发系统，你会考虑哪些关键因素？",
            "type": "情景问题",
            "difficulty": "困难",
            "evaluation_points": "考察系统设计能力和架构思维",
            "expected_answer": "能够从多个层面（缓存、数据库、消息队列、负载均衡等）考虑",
            "follow_up": "如何进行容量规划和性能测试？"
        },
        {
            "question": "团队中出现技术分歧时，你通常如何处理？",
            "type": "行为问题",
            "difficulty": "中等",
            "evaluation_points": "考察沟通能力和团队协作",
            "expected_answer": "能够理性分析、有效沟通、寻求共识",
            "follow_up": "有没有坚持己见最后证明是错误的经历？"
        }
    ])
    
    # 添加学习能力相关问题
    questions.append({
        "question": "你是如何保持技术学习和更新的？最近在学习什么新技术？",
        "type": "行为问题",
        "difficulty": "简单",
        "evaluation_points": "考察学习能力和自驱力",
        "expected_answer": "有明确的学习计划和方法，能够持续更新知识",
        "follow_up": "你认为什么样的学习方式最有效？"
    })
    
    # 根据面试轮次添加特定问题
    if round_type == "终面":
        questions.append({
            "question": "你的职业规划是什么？期望在我们公司获得怎样的发展？",
            "type": "行为问题",
            "difficulty": "简单",
            "evaluation_points": "考察职业规划和稳定性",
            "expected_answer": "有清晰的职业规划，且与公司发展方向匹配",
            "follow_up": "你认为达到这个目标需要具备哪些能力？"
        })
    
    return {"questions": questions}

def save_interview_questions(candidate_id, candidate_name, position, questions_data):
    """保存生成的面试问题到文件"""
    try:
        # 创建存储目录
        interview_dir = os.path.join(os.path.dirname(__file__), 'interview_questions')
        if not os.path.exists(interview_dir):
            os.makedirs(interview_dir)
        
        # 查找是否已有该候选人的问题文件
        existing_files = []
        for filename in os.listdir(interview_dir):
            if filename.startswith(f"{candidate_id}_") and filename.endswith('.json'):
                existing_files.append(filename)
        
        # 如果有现有文件，使用最新的文件名；否则创建新文件名
        if existing_files:
            # 使用最新的文件
            existing_files.sort(reverse=True)
            filename = existing_files[0]
        else:
            # 创建新文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{candidate_id}_{timestamp}.json"
        
        filepath = os.path.join(interview_dir, filename)
        
        # 保存数据
        save_data = {
            'candidateId': candidate_id,
            'candidateName': candidate_name,
            'position': position,
            'questions': questions_data.get('questions', []),
            'generatedTime': datetime.now().isoformat(),
            'version': '1.0'
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)
        
        print(f"面试问题已保存到: {filepath}")
        
    except Exception as e:
        print(f"保存面试问题失败: {str(e)}")

if __name__ == '__main__':
    # 在开发环境中运行
    app.run(
        host='0.0.0.0',  # 允许外部访问
        port=5000,       # 指定端口
        debug=True       # 开启调试模式
    )