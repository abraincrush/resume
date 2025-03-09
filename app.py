from backend import create_app, db
from flask_migrate import Migrate
from flask_cors import CORS
from flask import jsonify, request, make_response
from sqlalchemy import inspect
from backend.models import Resume, Position
import json
from datetime import datetime
import uuid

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

if __name__ == '__main__':
    # 在开发环境中运行
    app.run(
        host='0.0.0.0',  # 允许外部访问
        port=5000,       # 指定端口
        debug=True       # 开启调试模式
    )