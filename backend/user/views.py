from flask import request
from backend.user import user_bp, user_api
from backend import models, db
from flask_restful import Resource
import re
from backend.utils.token import generate_token, verify_token, login_required


@user_bp.route('/')
def index():
    return "user蓝图"

@user_bp.route('/login/', methods=['POST'])
def login():
    name = request.get_json().get('name')
    pwd = request.get_json().get('pwd')

    if not all([name, pwd]):
        return {'status': 400, 'msg': "参数不完整"}
    else:
        user = models.User.query.filter_by(name=name).first()
        if user:
            if user.check_password(pwd):
                token = generate_token({'id': user.id})
                # 返回用户名
                return {'status': 200, 'msg': "登录成功", 'data': {'token': token, 'name': user.name}}, 200
        return {'status': 400, 'msg': "用户名或密码错误"}
    
    
class Register(Resource):
    def post(self):
        name = request.get_json().get('name')
        pwd = request.get_json().get('pwd')
        real_pwd = request.get_json().get('real_pwd')
        
        if not all([name, pwd, real_pwd]):
            return {'status': 400, 'msg': '参数不完整'}
        
        if pwd != real_pwd:
            return {'status': 400, 'msg': '两次密码不一致'}
        
        if len(name) < 2:
            return {'status': 400, 'msg': '用户名不合法'}

        phone = request.get_json().get('phone')
        email = request.get_json().get('email')
        nick_name = request.get_json().get('nick_name')

        # 先检查是否为空，再进行正则验证
        if phone and not re.match(r'^1[3456789]\d{9}$', phone):
            return {'status': 400, 'msg': '手机号不合法'}
        if email and not re.match('^[a-zA-Z0-9_-]+@[a-zA-Z0-9_-]+(\.[a-zA-Z0-9_-]+)+$', email):
            return {'status': 400, 'msg': '邮箱不合法'}

        try:
            user = models.User.query.filter_by(name=name).first()
            if user:
                return {'status': 400, 'msg': '用户名已存在'}
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '服务器错误'}
                 
        user = models.User(name=name, phone=phone, email=email, nick_name=nick_name)
        user.password = pwd
        
        db.session.add(user)
        db.session.commit()
        return {'status': 200, 'msg': '注册成功'}, 200

    
user_api.add_resource(Register, '/register/')


@user_bp.route('/test/', methods=['GET'])    
@login_required
def test_login_required():
    return {'status':200, 'msg':'验证成功'}
    




