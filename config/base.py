import os

# 获取项目根目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 数据库配置
MYSQL_DIALECT = 'mysql'
MYSQL_DRIVER = 'pymysql'
MYSQL_USERNAME = 'root'
MYSQL_PASSWORD = '123456'
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_DB = 'shop_project'
MYSQL_CHARSET = 'utf8mb4'
SQLALCHEMY_DATABASE_URI = f'{MYSQL_DIALECT}+{MYSQL_DRIVER}://{MYSQL_USERNAME}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}?charset={MYSQL_CHARSET}'



# 基础配置
DEBUG = True
SECRET_KEY = os.urandom(16)
JSON_AS_ASCII = False

# JWT配置
JWT_EXPIRATION_DELTA = 60 * 60 * 24  # 24小时

# 文件上传配置
STATIC_FOLDER = os.path.join(BASE_DIR, 'backend/static')
MEDIA_FOLDER = os.path.join(BASE_DIR, 'backend/media')
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

# 确保目录存在
os.makedirs(STATIC_FOLDER, exist_ok=True)
os.makedirs(MEDIA_FOLDER, exist_ok=True)

# 上传文件配置
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# 简历上传目录
RESUME_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, 'resumes')
if not os.path.exists(RESUME_UPLOAD_FOLDER):
    os.makedirs(RESUME_UPLOAD_FOLDER)
