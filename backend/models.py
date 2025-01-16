from datetime import datetime

from werkzeug.security import generate_password_hash, check_password_hash

from backend import db

class BaseModel(object):
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

class User(db.Model, BaseModel):
    __tablename__ = 't_users'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), unique=True, nullable=False)
    pwd = db.Column(db.String(512))
    nick_name = db.Column(db.String(32))
    phone = db.Column(db.String(11))
    email = db.Column(db.String(32))  

    
    @property
    def password(self):
        return self.pwd
    
    @password.setter
    def password(self, pwd):
        self.pwd = generate_password_hash(pwd)
        
    def check_password(self, pwd):
        return check_password_hash(self.pwd, pwd)

class Position(db.Model, BaseModel):
    __tablename__ = 't_positions'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)  # 职位名称
    type = db.Column(db.String(50), nullable=False)  # full-time, part-time, intern
    education = db.Column(db.String(50), nullable=False)  # college, bachelor, master, phd
    description = db.Column(db.Text)  # 职位要求（选填）
    status = db.Column(db.String(20), default='active')  # active, closed
    
    # 关联技能需求
    skills = db.relationship('PositionSkill', backref='position', lazy=True, cascade='all, delete-orphan')

class PositionSkill(db.Model, BaseModel):
    __tablename__ = 't_position_skills'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    position_id = db.Column(db.Integer, db.ForeignKey('t_positions.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)  # 技能名称
    level = db.Column(db.Integer, nullable=False)  # 1: 了解, 2: 熟练, 3: 精通
