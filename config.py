import os

class Config:
    MYSQL_DIALECT = 'mysql'
    MYSQL_DRIVER = 'pymysql'
    MYSQL_USERNAME = 'root'
    MYSQL_PASSWORD = 'Zjqzh-0419'
    MYSQL_HOST = 'localhost'
    MYSQL_PORT = 3306
    MYSQL_DB = 'shop_project'
    MYSQL_CHARSET = 'utf8mb4'
    SQLALCHEMY_DATABASE_URI = f'{MYSQL_DIALECT}+{MYSQL_DRIVER}://{MYSQL_USERNAME}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}?charset={MYSQL_CHARSET}'
    
    SECRET_KEY = os.urandom(16)
    
    JSON_AS_ASCII = False
    
    JWT_EXPIRATION_DELTA = 60 * 60 * 24
     
class DevelopmentConfig(Config):
    DEBUG = True
    
class ProductConfig(Config):
    DEBUG = False
    
class TestConfig(Config):
    DEBUG = True
    
config_map = {
    'develop':DevelopmentConfig,
    'product':ProductConfig,
    'test':TestConfig
}