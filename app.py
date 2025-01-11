from backend import create_app, db
from flask_migrate import Migrate
from flask_cors import CORS

# 创建应用实例
app = create_app()

# 配置跨域
CORS(app, supports_credentials=True)

# 初始化数据库迁移
migrate = Migrate(app, db)

if __name__ == '__main__':
    # 在开发环境中运行
    app.run(
        host='0.0.0.0',  # 允许外部访问
        port=5000,       # 指定端口
        debug=True       # 开启调试模式
    )