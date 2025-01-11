# 智能招聘系统

一个集成了AI能力的现代招聘管理系统，支持简历解析、智能评估等功能。

## 主要功能
- 用户管理：注册、登录、权限控制
- 简历管理：上传、存储、查看
- 简历解析：自动提取简历信息
- AI评估：智能评估候选人
- 管理后台：数据统计和管理

## 本地开发环境搭建

### 1. 环境要求
- Python 3.8+
- Node.js 14+
- MySQL 5.7+

### 2. 后端环境配置
```bash
# 安装Python依赖
pip install -r requirements.txt

# 配置数据库
- 确保MySQL服务已启动
- 创建数据库：
mysql -u root -p
CREATE DATABASE shop_project DEFAULT CHARACTER SET utf8mb4;

# 初始化数据库
flask db upgrade
```

### 3. 前端环境配置
```bash
# 进入前端目录
cd frontend

# 安装依赖
yarn

# 启动开发服务器
yarn serve
```

### 4. 启动后端服务
```bash
# 在项目根目录下
python app.py
```

## 项目结构

```
recruitment-system/
├── backend/                    # 后端应用
│   ├── user/                  # 用户模块
│   ├── resume/                # 简历模块
│   ├── utils/                 # 工具函数
│   ├── static/                # 静态文件
│   └── media/                 # 上传文件
├── frontend/                  # Vue.js前端应用
│   ├── src/                  # 源代码
│   ├── public/               # 公共资源
│   └── package.json         # 前端依赖
├── config/                    # 配置文件
│   └── base.py               # 配置文件
├── requirements.txt           # Python依赖
└── app.py                    # 应用入口文件
```

## 开发说明

### 后端开发
- 配置文件：`config/base.py`
- 数据库配置：
  ```python
  MYSQL_USERNAME = 'root'  # 修改为你的数据库用户名
  MYSQL_PASSWORD = '123456'  # 修改为你的数据库密码
  ```
- 数据库迁移：
  ```bash
  flask db migrate  # 生成迁移文件
  flask db upgrade  # 应用迁移
  ```

### 前端开发
- 开发服务器：`http://localhost:8080`
- API接口：`http://localhost:5000`
- 组件库：Element Plus

## 注意事项

1. 端口使用：
   - 前端默认端口：8080
   - 后端默认端口：5000

2. 数据库配置：
   - 确保MySQL服务已启动
   - 检查用户名密码是否正确
   - 确保数据库已创建

3. 常见问题：
   - 如果前端依赖安装失败，尝试：`yarn install --network-timeout 100000`
   - 如果后端启动失败，检查：
     - MySQL服务是否启动
     - 数据库是否创建
     - 配置文件中的数据库连接信息是否正确

## 许可证

MIT License 