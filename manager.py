from backend import create_app, db
from flask_migrate import Migrate
from flask_cors import CORS

app = create_app()  
CORS(app, supports_credentials=True)

# 初始化数据库迁移
migrate = Migrate(app, db)

if __name__ == '__main__':
    app.run()