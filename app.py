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
        
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({
                'status': 404,
                'msg': '简历不存在'
            })
            
        resume.status = new_status
        db.session.commit()
        
        return jsonify({
            'status': 200,
            'msg': '状态更新成功'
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

if __name__ == '__main__':
    # 在开发环境中运行
    app.run(
        host='0.0.0.0',  # 允许外部访问
        port=5000,       # 指定端口
        debug=True       # 开启调试模式
    )