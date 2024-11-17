<template>
  <div class="register-container">
    <div class="register-box">
      <div class="logo">
        <img src="../assets/logo.png" alt="Logo" />
      </div>
      <h2>Register</h2>
      <el-form :model="user" :rules="userRules" ref="userFormRef" class="user_form">
        <el-form-item prop="name">
          <span class="required">*</span>
          <el-input v-model="user.name" placeholder="Username" :prefix-icon="User" />
        </el-form-item>
        <el-form-item prop="pwd">
          <span class="required">*</span>
          <el-input v-model="user.pwd" type="password" placeholder="Password" :prefix-icon="Lock" show-password />
        </el-form-item>
        <el-form-item prop="real_pwd">
          <span class="required">*</span>
          <el-input v-model="user.real_pwd" type="password" placeholder="Confirm Password" :prefix-icon="Lock"
            show-password />
        </el-form-item>
        <el-form-item prop="phone">
          <el-input v-model="user.phone" placeholder="Phone" :prefix-icon="Phone" />
        </el-form-item>
        <el-form-item prop="email">
          <el-input v-model="user.email" placeholder="Email" :prefix-icon="Message" />
        </el-form-item>
        <div class="button-group">
          <button type="button" class="register-button" @click="submitForm">Register</button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { Lock, User, Phone, Message } from '@element-plus/icons-vue';
import api from '@/api/index.js';
import 'element-plus/theme-chalk/el-message.css';
import { useRouter } from 'vue-router';

const user = reactive({
  name: '',
  pwd: '',
  real_pwd: '',
  phone: '',
  email: ''
});

const validateConfirmPassword = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('确认密码不能为空'));
  } else if (value !== user.pwd) {
    callback(new Error('两次密码输入不一致'));
  } else {
    callback(); // 验证通过
  }
};

const userRules = reactive({
  name: [
    { required: true, message: '用户名不能为空', trigger: 'blur' },
    { min: 3, max: 10, message: '长度在3到10个字符', trigger: 'blur' }
  ],
  pwd: [
    { required: true, message: '密码不能为空', trigger: 'blur' },
    { min: 6, max: 20, message: '长度在6到20个字符', trigger: 'blur' }
  ],
  real_pwd: [
    { required: true, message: '确认密码不能为空', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
  phone: [
    { pattern: /^1[3456789]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ],
  email: [
    { type: 'email', message: '邮箱格式不正确', trigger: 'blur' }
  ]
});

const userFormRef = ref(null);

const router = useRouter();

const submitForm = () => {
  userFormRef.value.validate((valid) => {
    if (valid) {
      const payload = {
        name: user.name,
        pwd: user.pwd,
        real_pwd: user.real_pwd,
        phone: user.phone || null, // 手机号非必填
        email: user.email || null  // 邮箱非必填
      };

      api.getRegister(payload).then(res => {
        if (res.data.status === 200) {
          ElMessage({
            message: res.data.msg,
            type: 'success',
          });
          router.push('/login');
        } else {
          ElMessage.warning(res.data.msg);
        }
      }).catch((error) => {
        console.error('请求错误:', error);
        ElMessage.error('服务器错误');
      });
    } else {
      console.log('验证失败');
      return false;
    }
  });
};


</script>

<style scoped>
.required {
  position: absolute;
  left: 0;
  top: 55%;
  transform: translateY(-50%);
  color: red;
  font-size: 16px;
}

.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: linear-gradient(120deg, #f6f3e1, #d5f7e1);
  font-family: 'Arial', sans-serif;
}


.register-box {
  background-color: white;
  padding: 20px;
  border-radius: 15px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  text-align: center;
  width: 450px;
}

.logo img {
  width: 80px;
}

h2 {
  margin-bottom: 20px;
  font-size: 24px;
  color: #333;
}

/* 输入框样式 */
.user_form .el-input {
  width: 90%;
  margin: 3px auto;
  border-radius: 5px;
  font-size: 16px;
  height: 45px;
  --el-input-focus-border-color: #b3d1a1;
}

/* 使用深度选择器调整错误提示的位置 */
::v-deep .el-form-item__content {
  position: relative;
}

::v-deep .el-form-item__error {
  position: absolute;
  top: 92%;
  left: 24px;
  transform: translateY(5px);
  color: #F56C6C;
  font-size: 14px;
  white-space: nowrap;
}

.button-group {
  padding: 3px 22.5px 20px 22.5px;
  width: 100%;
  display: flex;
  justify-content: space-between;
  box-sizing: border-box;
}

.button-group .register-button {
  width: 100%;
  padding: 10px;
  background-color: #ba5e29;
  border-radius: 5px;
  color: white;
  font-size: 18px;
  cursor: pointer;
  transition: background-color 0.3s ease, box-shadow 0.3s ease;
  border: 1px solid transparent;
  flex: 1;
}

.button-group .register-button:hover {
  background-color: #d07034;
  box-shadow: 0 0 8px rgba(208, 112, 52, 0.3);
}
</style>
