<template>
  <el-dialog
    v-model="dialogVisible"
    title="简历初筛"
    width="500px"
    :close-on-click-modal="false"
    :close-on-press-escape="false"
  >
    <el-form ref="formRef" :model="form" label-width="100px">
      <!-- 学历要求 -->
      <el-form-item label="最低学历" prop="education">
        <el-select v-model="form.education" placeholder="请选择最低学历要求">
          <el-option
            v-for="item in educationOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>

      <!-- 工作经验 -->
      <el-form-item label="工作经验" prop="experience">
        <div class="experience-input">
          <el-select v-model="form.experience" placeholder="请选择工作经验要求" class="experience-select">
            <el-option
              v-for="item in experienceOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
          <!-- 自定义工作年限输入框 -->
          <el-input
            v-if="form.experience === 'custom'"
            v-model="form.customExperience"
            type="number"
            class="custom-year-input"
            placeholder="请输入年限"
          >
            <template #append>年以上</template>
          </el-input>
        </div>
      </el-form-item>

      <!-- 自定义要求 -->
      <el-form-item label="其他要求" prop="customRequirements">
        <el-input
          v-model="form.customRequirements"
          type="textarea"
          :rows="4"
          placeholder="请输入其他硬性要求，每行一条"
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
import { ref, watch, defineProps, defineEmits } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps({
  visible: {
    type: Boolean,
    required: true
  }
})

const emit = defineEmits(['update:visible', 'confirm', 'cancel'])

// 表单引用
const formRef = ref(null)

// 对话框可见性
const dialogVisible = ref(props.visible)

// 监听visible属性变化
watch(() => props.visible, (newVal) => {
  dialogVisible.value = newVal
})

// 监听对话框可见性变化
watch(dialogVisible, (newVal) => {
  emit('update:visible', newVal)
})

// 表单数据
const form = ref({
  education: '',
  experience: '',
  customExperience: '',
  customRequirements: ''
})

// 学历选项
const educationOptions = [
  { value: 'none', label: '不限' },
  { value: 'high_school', label: '高中' },
  { value: 'college', label: '大专' },
  { value: 'bachelor', label: '本科' },
  { value: 'master', label: '硕士' },
  { value: 'phd', label: '博士' }
]

// 工作经验选项
const experienceOptions = [
  { value: '0', label: '不限' },
  { value: 'internship', label: '有实习经验' },
  { value: '1', label: '1年以上' },
  { value: '3', label: '3年以上' },
  { value: 'custom', label: '自定义' }
]

// 确认按钮处理
const handleConfirm = () => {
  if (form.value.experience === 'custom' && !form.value.customExperience) {
    ElMessage.warning('请填写自定义工作年限')
    return
  }

  emit('confirm', {
    education: form.value.education,
    experience: form.value.experience === 'custom' ? `${form.value.customExperience}年以上` : form.value.experience,
    customRequirements: form.value.customRequirements.split('\n').filter(item => item.trim())
  })
}

// 取消按钮处理
const handleCancel = () => {
  form.value = {
    education: '',
    experience: '',
    customExperience: '',
    customRequirements: ''
  }
  emit('cancel')
}
</script>

<style scoped>
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.experience-input {
  display: flex;
  gap: 10px;
  align-items: center;
}

.experience-select {
  width: 140px;
}

.custom-year-input {
  width: 140px;
}
</style> 