# 智能招聘系统

一个集成了AI能力的现代招聘管理系统，支持简历解析、智能评估等功能。

## 重要提示

在进行任何操作前，建议先备份重要代码。

## 本地开发环境搭建

### 1. 获取项目代码
```bash
# 方式一：克隆项目（新团队成员）
git clone [项目地址]
cd shop_project

# 方式二：已有本地代码，拉取最新更新
git pull origin main
```

### 2. 后端环境配置
```bash
# 创建并激活虚拟环境（建议）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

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

## 团队协作指南

### 开发流程

1. 更新本地代码
```bash
git pull origin main
```

2. 创建功能分支
```bash
git checkout -b feature/功能名称
# 例如：git checkout -b feature/user-login
```

3. 提交代码
```bash
# 查看改动
git status

# 添加改动
git add .

# 提交改动
git commit -m "描述你的改动"
# 例如：git commit -m "实现用户登录功能"

# 推送到远程
git push origin feature/功能名称
```

4. 合并代码
- 在 Git 平台（如 GitHub）创建 Pull Request
- 等待代码审查
- 解决冲突（如果有）
- 合并到主分支

### 分支管理
- `main`: 主分支，保持稳定
- `feature/*`: 功能分支，用于开发新功能
- `bugfix/*`: 修复分支，用于修复问题
- `release/*`: 发布分支，用于版本发布

### 代码提交规范
- feat: 新功能
- fix: 修复bug
- docs: 文档更新
- style: 代码格式调整
- refactor: 重构代码
- test: 测试相关
- chore: 其他修改

例如：`git commit -m "feat: 添加用户登录功能"`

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

1. 确保服务端口未被占用：
   - 前端默认端口：8080
   - 后端默认端口：5000

2. 数据库配置：
   - 默认使用MySQL
   - 确保数据库服务已启动
   - 检查用户名密码是否正确

3. 常见问题：
   - 如果前端依赖安装失败，尝试：`yarn install --network-timeout 100000`
   - 如果后端启动失败，检查：
     - MySQL服务是否启动
     - 数据库是否创建
     - 配置文件中的数据库连接信息是否正确
   
   - 如果遇到git冲突：
     ```bash
     # 更新主分支
     git checkout main
     git pull origin main
     
     # 切回功能分支并合并主分支
     git checkout feature/your-feature
     git merge main
     
     # 解决冲突后
     git add .
     git commit -m "resolve conflicts"
     ```

   - 如果推送代码被拒绝：
     ```bash
     # 方案一：如果确定使用本地代码覆盖远程（谨慎使用）
     git push -f origin master  # 或 main
     
     # 方案二：合并远程更改（推荐）
     git fetch origin
     git pull origin master    # 或 main
     # 解决冲突后
     git add .
     git commit -m "merge: 解决冲突"
     git push origin master    # 或 main
     ```

## 许可证

MIT License 