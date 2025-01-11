import jwt
from flask import current_app
import time
from functools import wraps
from flask import request


def generate_token(data):
    data.update({'exp':time.time()+current_app.config['JWT_EXPIRATION_DELTA']})
    token = jwt.encode(data, current_app.config['SECRET_KEY'], algorithm='HS256')
    return token

def verify_token(token):
    try:
        data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithm='HS256')
    except Exception as e:
        return None
    return data
    
def login_required(view_func):
    @wraps(view_func)
    def verify_token_info(*args, **kwargs):
        token = request.headers.get('token')
        if verify_token(token):
            return view_func(*args, **kwargs)
        else:
            return {'status':401, 'msg':'token无效'}
        
    return verify_token_info