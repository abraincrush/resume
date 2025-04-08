<template>
  <el-dialog
    title="设置初筛标准"
    :modelValue="visible"
    @update:modelValue="$emit('update:visible')"
    width="500px"
    :close-on-click-modal="false"
  >
    <el-form 
      :model="form" 
      :rules="rules"
      ref="formRef"
      label-width="100px"
    >
      <el-form-item 
        label="学历要求" 
        prop="education"
        required
      >
        <el-select v-model="form.education" placeholder="请选择">
          <el-option label="不限" value="any" />
          <el-option label="大专" value="college" />
          <el-option label="本科" value="bachelor" />
          <el-option label="硕士" value="master" />
          <el-option label="博士" value="phd" />
        </el-select>
      </el-form-item>
      
      <el-form-item 
        label="工作经验" 
        prop="experience"
        required
      >
        <el-input-number 
          v-model="form.experience" 
          :min="0"
          :max="20"
          placeholder="年"
          :controls="true"
        />
      </el-form-item>
      
      <el-form-item 
        label="其他要求" 
        prop="customRequirements"
      >
        <el-input
          type="textarea"
          v-model="form.customRequirements"
          :rows="3"
          placeholder="每行一个要求（选填）"
        />
      </el-form-item>
    </el-form>
    
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" @click="handleConfirm">确定</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, defineProps, defineEmits } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps({
  visible: Boolean
})

const emit = defineEmits(['update:visible', 'confirm', 'cancel'])

const formRef = ref(null)

// 表单数据
const form = ref({
  education: 'phd',  // 默认选择博士
  experience: 4,     // 默认4年经验
  customRequirements: ''
})

// 表单验证规则
const rules = {
  education: [
    { required: true, message: '请选择学历要求', trigger: 'change' }
  ],
  experience: [
    { required: true, type: 'number', message: '请设置工作经验要求', trigger: 'change' }
  ]
}

// 确认按钮处理
const handleConfirm = async () => {
  if (!formRef.value) return
  
  try {
    await formRef.value.validate()
    
    // 构造初筛参数
    const requirements = {
      education: form.value.education,
      experience: String(form.value.experience),  // 转换为字符串
      customRequirements: form.value.customRequirements
        .split('\n')
        .filter(item => item.trim())
    }
    
    emit('confirm', requirements)
    emit('update:visible', false)
    
    // 重置表单
    form.value = {
      education: 'phd',
      experience: 4,
      customRequirements: ''
    }
  } catch (error) {
    ElMessage.warning('请填写必填项')
  }
}

// 取消按钮处理
const handleCancel = () => {
  // 重置表单
  form.value = {
    education: 'phd',
    experience: 4,
    customRequirements: ''
  }
  if (formRef.value) {
    formRef.value.resetFields()
  }
  emit('cancel')
  emit('update:visible', false)
}
</script>

<style scoped>
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 必填项的标签样式 */
:deep(.el-form-item.is-required .el-form-item__label::before) {
  content: '*';
  color: var(--el-color-danger);
  margin-right: 4px;
}
</style> 