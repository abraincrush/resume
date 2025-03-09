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

class Resume(db.Model, BaseModel):
    __tablename__ = 't_resumes'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)  # 原始文件名
    file_path = db.Column(db.String(255), nullable=False)  # 存储路径
    file_type = db.Column(db.String(20), nullable=False)  # 文件类型
    file_size = db.Column(db.Integer, nullable=False)  # 文件大小（字节）
    status = db.Column(db.String(20), default='pending')  # 简历状态：pending-待初筛，passed-已通过，failed-未通过
    screening_time = db.Column(db.DateTime)  # 初筛时间
    screening_result = db.Column(db.JSON)  # 初筛结果，包含教育背景匹配、工作经验匹配等信息
    evaluation = db.Column(db.Text)  # 存储评估结果（JSON字符串）
    evaluation_date = db.Column(db.DateTime)  # 评估日期
    evaluation_status = db.Column(db.String(20))  # 评估状态
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'status': self.status,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else None,
            'screening_time': self.screening_time.strftime('%Y-%m-%d %H:%M:%S') if self.screening_time else None,
            'screening_result': self.screening_result
        }
