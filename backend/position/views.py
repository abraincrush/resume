from flask import request, jsonify
from backend import db
from backend.models import Position, PositionSkill
from backend.utils.token import login_required
from . import position

@position.route('/positions', methods=['POST'])
def create_position():
    """创建新职位"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['name', 'type', 'education', 'skills']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'code': 400,
                    'message': f'Missing required field: {field}'
                }), 400
        
        # 验证字段值
        valid_types = ['full-time', 'part-time', 'intern']
        if data['type'] not in valid_types:
            return jsonify({
                'code': 400,
                'message': f'Invalid type. Must be one of: {", ".join(valid_types)}'
            }), 400
            
        valid_education = ['college', 'bachelor', 'master', 'phd']
        if data['education'] not in valid_education:
            return jsonify({
                'code': 400,
                'message': f'Invalid education. Must be one of: {", ".join(valid_education)}'
            }), 400
            
        # 创建职位
        position = Position(
            name=data['name'],
            type=data['type'],
            education=data['education'],
            description=data.get('description', '')
        )
        
        # 添加技能需求
        skills = data.get('skills', [])
        if not isinstance(skills, list):
            return jsonify({
                'code': 400,
                'message': 'Skills must be a list'
            }), 400
            
        for skill_data in skills:
            if not isinstance(skill_data, dict) or 'name' not in skill_data or 'level' not in skill_data:
                return jsonify({
                    'code': 400,
                    'message': 'Each skill must have name and level'
                }), 400
                
            if not isinstance(skill_data['level'], int) or skill_data['level'] not in [1, 2, 3]:
                return jsonify({
                    'code': 400,
                    'message': 'Skill level must be 1, 2, or 3'
                }), 400
                
            skill = PositionSkill(
                name=skill_data['name'],
                level=skill_data['level']
            )
            position.skills.append(skill)
        
        # 保存到数据库
        db.session.add(position)
        db.session.commit()
        
        return jsonify({
            'code': 200,
            'message': 'Position created successfully',
            'data': {
                'id': position.id,
                'name': position.name,
                'type': position.type,
                'education': position.education,
                'description': position.description,
                'skills': [{
                    'name': skill.name,
                    'level': skill.level
                } for skill in position.skills],
                'create_time': position.create_time.strftime('%Y-%m-%d %H:%M:%S')
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'code': 500,
            'message': f'Internal server error: {str(e)}'
        }), 500

@position.route('/positions', methods=['GET'])
def get_positions():
    """获取职位列表"""
    try:
        positions = Position.query.filter_by(status='active').all()
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': [{
                'id': pos.id,
                'name': pos.name,
                'type': pos.type,
                'education': pos.education,
                'description': pos.description,
                'skills': [{
                    'name': skill.name,
                    'level': skill.level
                } for skill in pos.skills],
                'create_time': pos.create_time.strftime('%Y-%m-%d %H:%M:%S')
            } for pos in positions]
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'Internal server error: {str(e)}'
        }), 500 