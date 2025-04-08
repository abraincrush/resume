<template>
    <el-container style="height: 100vh;">
        <el-header class="header">
            <div class="logo">
                <span>减历</span>
            </div>
            <div class="message">
                <el-icon class="bell">
                    <Bell />
                </el-icon>
                <div class="user">
                    <div class="avatar-wrapper"></div>
                    <span class="username">{{ username }}</span>
                </div>
                <el-icon class="switchbuttom">
                    <SwitchButton />
                </el-icon>
            </div>
        </el-header>
        <el-container class="aside-main">
            <el-aside class="aside-container">
                <el-button type="primary" class="new-evaluation-btn" @click="openDialog">创建新的简历评估</el-button>
                <div class="search-wrapper">
                    <el-input placeholder="搜索简历" v-model="searchQuery" prefix-icon="el-icon-search"
                        class="search-input">
                        <template #append>
                            <el-icon>
                                <Search />
                            </el-icon>
                        </template>
                    </el-input>
                </div>
                <el-divider class="custom-divider"></el-divider>
                <el-scrollbar class="resume-list">
                  <el-card v-for="resume in resumes" :key="resume.id" class="resume-item">
                    <div class="resume-content">
                      <div class="resume-info">
                        <p class="name">{{ resume.evaluation?.name || "姓名未知" }}</p>
                        <p class="job">{{ resume.evaluation?.job || "职位未知"}}</p>
                      </div>
                      <img :src="resume.evaluation?.avatar || resume.avatar" alt="avatar" class="avatar" />
                    </div>
                  </el-card>
                </el-scrollbar>
            </el-aside>
            <el-main class="main-content">
                <div class="main-container">
                    <!-- 左列 -->
                    <div class="main-left">
                        <div class="requirement-box">
                            <h3>职业要求</h3>
                            <p>例如：需要精通Vue.js，有至少3年的开发经验等。</p>
                        </div>
                        <div class="resume-overview-box">
                            <h3>简历内容概述</h3>
                            <p>这里是简历的概述内容，例如：教育背景、工作经历等。</p>
                        </div>
                        <button class="view-resume-button">查看原始简历文件内容</button>
                    </div>
                    <!-- 右列 -->
                    <div class="main-right">
                        <div class="suggestions-box">
                            <h3>综合建议</h3>
                            <p>例如：建议在简历中添加更多的项目经验等。</p>
                        </div>
                        <div class="evaluation-box">
                            <div class="header-point">
                                <div class="evaluation-header">
                                    整体评价
                                </div>
                                <div class="evaluation-point">
                                    总评分：8.2/10
                                </div>                                
                            </div>
                            <div class="evaluation-overview">
                                <p><b>综合评价：</b>张三在技术技能、工作经验和项目成果方面表现优异，具备扎实的专业知识和丰富的实践经验。同时，他在团队合作和问题解决方面也表现出色，是一个全面发展的软件工程师候选人。</p>
                            </div>
                            <div class="evaluation-item">
                                <div class="left-item">
                                    <div class="education-background item">
                                        
                                    </div>
                                    <div class="tech-skills item">
                                        
                                    </div>
                                    <div class="soft-skills item">
                                        
                                    </div>
                                </div>
                                <div class="right-item">
                                    <div class="expirence item">
                                        
                                    </div>
                                    <div class="achievement item">
                                        
                                    </div>
                                    <div class="contribution item">
                                        
                                    </div>
                                </div>
                            </div>
                            <div class="evaluation-button">
                                <button>不满意，重新分析</button>
                            </div>
                        </div>
                    </div>
                </div>
            </el-main>
        </el-container>
        <el-footer>Footer</el-footer>
    </el-container>

    <div v-if="dialogVisible" class="custom-modal">
        <div class="modal-content">
            <!-- 关闭按钮 -->
            <span class="close" @click="closeDialog">&times;</span>

            <!-- 模态框标题 -->
            <h2 class="modal-title">创建新的简历评估</h2>

            <!-- 上传简历 -->
            <div class="file-upload">
            <label class="upload-label" for="fileUpload">点击上传简历</label>
            <input type="file" id="fileUpload" @change="handleFileUpload" />
            </div>

            <!-- 简历列表展示 -->
            <div class="resume-list">
            <h3 class="list-title">已上传简历</h3>
            <ul>
                <li v-for="resume in resumesData" :key="resume.name" class="resume-item">
                <span class="resume-name">{{ resume.name }}</span>
                <button class="btn-view" @click="viewResume(resume)">查看</button>
                <button class="btn-evaluation" @click="evaluateResume(resume)">评估</button>
                </li>
            </ul>
            </div>

            <!-- 底部关闭按钮 -->
            <div class="modal-footer">
            <button class="btn-close" @click="closeDialog">关闭</button>
            </div>
        </div>
    </div>


</template>

<script setup>
import { Bell, SwitchButton, Search } from '@element-plus/icons-vue'
import { ref, computed } from 'vue'
import { ElMessageBox } from 'element-plus'

const searchQuery = ref('')
const resumes = ref([
])

const filteredResumes = computed(() =>
    resumes.value.filter(resume =>
        resume.name.includes(searchQuery.value) || resume.position.includes(searchQuery.value)
    )
)

const dialogVisible = ref(false);  // 控制模态框显示
const resumesData = ref([]);       // 存储简历列表数据
const username = ref("");


onMounted(() => {
      // 从 sessionStorage 中获取用户名
      username.value = sessionStorage.getItem("username") || "游客";
});

// 打开模态框
const openDialog = () => {
  dialogVisible.value = true;
  fetchResumes();  // 打开模态框时获取简历列表
};

// 关闭模态框
const closeDialog = () => {
  dialogVisible.value = false;
};

// 上传文件
const handleFileUpload = (event) => {
  const file = event.target.files[0];
  if (file) {
    // 创建 FormData 对象来上传文件
    const formData = new FormData();
    formData.append('resume', file);

    // 调用后端的上传 API
    fetch('http://127.0.0.1:5000/resume/upload-resume/', {
      method: 'POST',
      body: formData,
    })
    .then(response => response.json())
    .then(data => {
      if (data.status === 200) {
        alert('上传成功');
        fetchResumes();  // 上传成功后重新加载简历列表
      } else {
        alert('上传失败：' + data.msg);
      }
    })
    .catch(error => {
      alert('上传请求失败');
    });
  }
};

// 获取简历列表
const fetchResumes = () => {
  fetch('http://127.0.0.1:5000/resume/list-resumes/', {
  })
  .then(response => response.json())
  .then(data => {
    if (data.status === 200) {
      resumesData.value = data.resumes;
    } else {
      alert('获取简历列表失败');
    }
  })
  .catch(() => {
    alert('请求简历列表失败');
  });
};

// 查看/下载简历
const viewResume = (resume) => {
  window.open(`http://127.0.0.1:5000/resume/${resume.name}`, '_blank');
};



const evaluateResume = (resume) => {
  const dataToSend = { resumeName: resume.name };  // 发送简历的名称

  fetch('http://127.0.0.1:5000/resume/evaluate/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(dataToSend),
  })
  .then(response => response.json())
  .then(data => {
    if (data.status === 200) {
      console.log('评估内容:', data);  // 调试日志
      console.log(JSON.stringify(data));  // 输出完整的评估数据

      // 从评估数据中提取内容
      const content = data.evaluation.output.choices[0].message.content;
      // 使用正则表达式提取 "name" 和 "job"
      const nameMatch = content.match(/"name":\s*"([^"]*)"/);
      const jobMatch = content.match(/"job":\s*"([^"]*)"/);
      console.log('提取的姓名:', nameMatch ? nameMatch[1] : '未知姓名');
      console.log('提取的职位:', jobMatch ? jobMatch[1] : '未知职位');      

      // 更新简历对象
      const updatedResume = {
        ...resume,  // 保留原始简历信息
        evaluation: {
          name: nameMatch ? nameMatch[1] : '未知姓名',
          job: jobMatch ? jobMatch[1] : '未知职位',
          avatar: 'https://via.placeholder.com/50'
        }
      };

      // 找到 resumes 数组中的简历并更新
      const index = resumes.value.findIndex(r => r.id === resume.id);
      if (index === -1) {
        // If the resume doesn't exist, add it
        resumes.value.push(updatedResume);
      } else {
        // If the resume exists, update it (you'd use splice here)
        resumes.value.splice(index, 1, updatedResume);
      }
    } else {
      alert('评估失败: ' + data.msg);
    }
  })
  .catch(error => {
    console.error('评估请求失败:', error);
    alert('评估请求失败');
  });
};

// 添加删除方法
const handleDelete = async (resume) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除简历"${resume.name}"吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const response = await fetch(`/resume/${resume.id}`, {
      method: 'DELETE'
    })
    const data = await response.json()
    
    if (data.status === 200) {
      ElMessage.success('删除成功')
      // 从列表中移除该简历
      if (resume.status === 'pending') {
        resumes.value = resumes.value.filter(r => r.id !== resume.id)
      } else {
        resumes.value = resumes.value.filter(r => r.id !== resume.id)
      }
    } else {
      ElMessage.error(data.msg || '删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {  // 忽略取消操作的错误
      console.error('删除简历失败:', error)
      ElMessage.error('删除失败，请重试')
    }
  }
}

</script>

<style scoped>

html, body{
    height: 100%;
    margin: 0px;
    padding: 0px;
    box-sizing: border-box;

}

.el-container {
    display: flex;
    flex-direction: column;
    height: 100vh;
    overflow: hidden;
}

.el-header {
    height: 60px;
    background: #d8d8d8;
    display: flex;
    align-items: center;
    padding: 0 20px;
}

.logo {
    font-family: Alimama ShuHeiTi;
    font-size: 40px;
    font-weight: bold;
    color: #3d3d3d;
    margin-bottom: 5px;
}

.message {
    margin-left: auto;
    display: flex;
    align-items: center;
    gap: 20px;
}

.user {
    display: flex;
    align-items: center;
}

.bell {
    font-size: 24px;
    margin-top: 3px;
}

.switchbuttom {
    font-size: 24px;
}

.avatar-wrapper {
    width: 25px;
    height: 25px;
    border-radius: 50%;
    background-image: url('@/assets/profile.png');
    background-size: cover;
    background-position: center;
    margin-right: 8px;
}

.username {
    font-size: 20px;
    font-weight: 500;
    color: #333;
}

.el-footer {
    height: 20px;
    background-color: #b3c0d1;
    text-align: center;
    line-height: 20px;
}

.el-main {
    flex: 1;
    background-color: #e9eef3;
    padding: 20px;
    overflow-y: auto;
}

/* 侧边栏样式 */
.el-aside {
    width: 300px;
    display: flex;
    flex-direction: column;
    background-color: white;
    padding: 20px;
    height: calc(100vh - 80px);
}

.new-evaluation-btn {
    margin-bottom: 20px;
    width: 100%;
    height: 60px;
    font-size: 20px;
    border-radius: 10px;
}

.search-wrapper {
    width: 100%;
    box-sizing: border-box;
}

.custom-divider {
    border-color: grey;
    border-width: 2px;
}

.resume-list {
    flex: 1;
    overflow-y: auto;
    padding-right: 15px;
}

.resume-item {
    margin-bottom: 10px;
    border-radius: 10px;
}

.resume-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.resume-info {
    display: flex;
    flex-direction: column;
}

.avatar {
    width: 50px;
    height: 50px;
    border-radius: 50%;
}

.name {
    font-weight: bold;
    margin: 0;
}

.position {
    color: #666;
    margin: 0;
}

.aside-main {
    display: flex;
    flex-direction: row;
}

.main-content {
    background-color: #f5f5f5;
}

.main-container {
    display: flex;
    gap: 20px;
    height: 80vh;
}

.main-left{
    flex-basis: 500px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    height: 86vh;
}

.main-right{
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 20px;
    height: 86vh;
}

.requirement-box  {
    flex-grow: 1;
    background-color: #ffffff;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.resume-overview-box {
    flex-grow: 1;
    background-color: #ffffff;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.view-resume-button {
    background-color: #409eff;
    width: 100%;
    height: 40px;
    font-size: 14px;
    color: white;
    border: 0px;
    border-radius: 5px;
    cursor: pointer;
}
.view-resume-button:hover{
    background-color: #79bbff;
}
.suggestions-box {
    background-color: #ffffff;
    flex-grow: 1;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
.evaluation-box {
    padding: 0px;
    padding-left: 5px;
    padding-right: 5px;
    display: flex;
    flex-direction: column;
}
.evaluation-box .header-point {
    justify-content: space-between;
    display: flex;
    align-items: center;
}
.evaluation-box .evaluation-header {
    font-weight: bold;
    font-size: 16px;
}
.evaluation-box .evaluation-point {
    font-weight: bold;
    font-size: 16px;
}
.evaluation-overview {
    font-size: 16px;
    margin-top: 5px;
}

.evaluation-item {
    display: flex;
    flex-direction: row;
    justify-content: space-around;
}

.evaluation-item 
.left-item, .right-item {
    display: flex;
    flex-direction: column;
    gap: 15px;
}

.evaluation-item .item {
    border-radius: 10px;
    border: 1px solid #333;
    width: 300px;
    height: 90px;
    background-color: #f5f5f5; /* 柔和的背景颜色 */
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); /* 添加阴影效果 */
    padding: 15px; /* 添加内边距 */
    font-family: Arial, sans-serif; /* 改进字体 */
    font-size: 16px; /* 设置字体大小 */
    color: #333; /* 设置字体颜色 */
    display: flex; /* 使用 Flex 布局 */
    align-items: center; /* 垂直居中 */
    justify-content: center; /* 水平居中 */
    transition: transform 0.3s ease, box-shadow 0.3s ease; /* 添加交互效果 */
}

.evaluation-item .item:hover {
    transform: translateY(-5px); /* 悬停时提升 */
    box-shadow: 0 6px 8px rgba(0, 0, 0, 0.15); /* 悬停时加深阴影 */
}


.evaluation-button {
    margin-top: 10px;
    display: flex;
    align-items: center;

}

.evaluation-button  button {
    background-color: #409eff;
    width: 100%;
    height: 40px;
    border: 0px;
    margin-bottom: 0px;
    font-size: 14px;
    color: white;
    border-radius: 5px;
    cursor: pointer;
}
.evaluation-button button:hover{
    background-color: #79bbff;
}

/* 模态框背景 */
.custom-modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

/* 模态框内容 */
.modal-content {
  background-color: white;
  padding: 30px;
  border-radius: 8px;
  width: 600px;
  max-width: 90%;
  box-shadow: 0 15px 30px rgba(0, 0, 0, 0.2);
  position: relative;
  animation: fadeIn 0.4s ease;
}

/* 标题样式 */
.modal-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 20px;
  text-align: center;
  color: #333;
}

/* 关闭按钮 */
.close {
  position: absolute;
  top: 15px;
  right: 20px;
  font-size: 24px;
  cursor: pointer;
  color: #555;
  transition: color 0.3s;
}

.close:hover {
  color: #ff5c5c;
}

/* 上传区域样式 */
.file-upload {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 20px;
}

.upload-label {
  background-color: #007bff;
  color: white;
  padding: 12px 25px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  transition: background-color 0.3s ease;
}

.upload-label:hover {
  background-color: #0056b3;
}

input[type="file"] {
  display: none;
}

/* 简历列表 */
.resume-list {
  margin-bottom: 20px;
}

.list-title {
  font-size: 18px;
  font-weight: 500;
  color: #444;
  margin-bottom: 10px;
  text-align: left;
}

ul {
  list-style: none;
  padding: 0;
  margin: 0;
  max-height: 200px;
  overflow-y: auto;
}

.resume-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  border-bottom: 1px solid #e0e0e0;
}

.resume-item:last-child {
  border-bottom: none;
}

.resume-name {
  font-size: 16px;
  color: #333;
}

.resume-item {
    display: flex;                  /* 使用 flex 布局 */
    justify-content: flex-start;    /* 内容左对齐 */
    align-items: center;            /* 垂直居中对齐 */
    margin-bottom: 10px;            /* 每个 resume-item 之间的间隔 */
}

.resume-name {
    flex-grow: 1;                   /* 名字部分占据剩余空间 */
}

.btn-view,
.btn-evaluation {
    background-color: #28a745;
    color: white;
    border: none;
    padding: 8px 15px;              /* 设置按钮的内边距 */
    width: 60px;                   /* 设置固定宽度，确保按钮对齐 */
    height: 40px;                   /* 固定按钮的高度 */
    border-radius: 4px;
    cursor: pointer;
    font-size: 14px;
    transition: background-color 0.3s ease;
}

.btn-view {
    margin-right: 10px;             /* 设置查看按钮与评估按钮之间的间隙 */
}

.btn-view:hover,
.btn-evaluation:hover {
    background-color: #218838;
}


/* 底部关闭按钮 */
.modal-footer {
  text-align: center;
}

.btn-close {
  background-color: #dc3545;
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  transition: background-color 0.3s ease;
}

.btn-close:hover {
  background-color: #c82333;
}

/* 动画效果 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-10%);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.resume-actions {
  display: flex;
  gap: 8px;
}

.resume-item {
  /* 添加鼠标悬停效果 */
  &:hover {
    .resume-actions {
      opacity: 1;
    }
  }
}

.resume-actions {
  /* 默认隐藏删除按钮 */
  opacity: 0;
  transition: opacity 0.3s;
}

</style>
