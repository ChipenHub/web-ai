<template>
  <div class="algorithm-version-detail">
    <!-- 顶部导航栏 -->
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <!-- 面包屑导航 -->
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/algorithm' }">算法 </el-breadcrumb-item>
          <el-breadcrumb-item> {{ algorithmInfo.name  }} / 版本详情</el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 页面标题 -->
        <div slot="header" class="header-box">
          <span class="title">{{ versionInfo.version_name  }}版本详情</span>
        </div>

        <!-- 版本基本信息（新增标签显示行） -->
        <div class="info-section">
          <div class="info-content">
            <div class="info-row">
              <div class="info-label">生成时间：</div>
              <div class="info-value">{{ formatDateTime(versionInfo.generation_time) }}</div>
            </div>
            <div class="info-row">
              <div class="info-label">继承自：</div>
              <div class="info-value">{{ getInheritedFromDisplay() }}</div>
            </div>
            <div class="info-row">
              <div class="info-label">状态：</div>
              <div class="info-value">
                <el-tag 
                  :type="getStatusType(versionInfo.status)"
                  size="small"
                >
                  {{ getStatusText(versionInfo.status) }}
                </el-tag>
              </div>
            </div>
            <!-- 新增：标签显示行（支持多标签） -->
            <div class="info-row">
              <div class="info-label">标签：</div>
              <div class="info-value tag-container">
                <!-- 遍历标签数组，渲染所有标签 -->
                <el-tag 
                  size="small" 
                  v-for="(tagText, index) in formatTags()" 
                  :key="index"
                  class="tag-item"
                >
                  {{ tagText }}
                </el-tag>
                <!-- 无标签时显示默认文本 -->
                <span v-if="!formatTags().length" class="no-tag">暂无标签</span>
              </div>
            </div>
            <div class="info-row">
              <div class="info-label">版本描述：</div>
              <div class="info-value">{{ versionInfo.description || '暂无描述' }}</div>
            </div>
          </div>
        </div>

        <!-- 算法脚本 -->
        <div class="script-section">
          <div class="section-header">
            <h3>算法脚本</h3>
            <el-button type="primary" size="small" @click="downloadScript">
              下载
            </el-button>
          </div>
          <div class="script-content">
            <pre><code>{{ versionInfo.algorithm_script || '暂无脚本内容' }}</code></pre>
          </div>
        </div>
        <div class="action-section">
          <el-button @click="onBackToList">返回列表</el-button>
        </div>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { algorithmAPI } from '../api/algorithm'
import TopNav from '../components/train/TopNav.vue'

const route = useRoute()
const router = useRouter()
const algorithmId = route.params.id
const versionId = route.params.versionId

const algorithmInfo = ref({})
const versionInfo = ref({})


/* 标签映射表（动态获取） */
const tagMap = ref([])

/* 新增：模拟数据（API失败时使用） */
const mockAlgorithmInfo = {
  id: algorithmId || '1001',
  name: '预测算法',
  creator: 'a'
}
const mockVersionInfo = {
  version_name: 'v2.1',
  description: '优化特征提取逻辑，提升预测准确率',
  status: 'published',
  tags: [1, 3], // 多标签：线性回归（ID=1）、线性回归（ID=3）
  generation_time: '2025-09-10 16:45:00',
  algorithm_script: `def predict_user_behavior(user_features):
    score = (user_features['click_count'] * 0.3 + 
             user_features['browse_duration'] * 0.2) * time_decay
    return 1 if score > 5 else 0`,
  inherited_from: 'v2.0'
}

const fetchAlgorithmInfo = async () => {
  try {
    const res = await algorithmAPI.getAlgorithmById(algorithmId)
    if (res.data.status === 'success') {
      algorithmInfo.value = res.data.data
    } else {
      ElMessage.error('获取算法信息失败: ' + res.data.message)
      /* 新增：API失败时加载模拟数据 */
      algorithmInfo.value = mockAlgorithmInfo
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('获取算法信息失败: ' + (error.response?.data?.message || error.message))
    /* 新增：网络错误时加载模拟数据 */
    algorithmInfo.value = mockAlgorithmInfo
  }
}

const fetchVersionInfo = async () => {
  try {
    const response = await algorithmAPI.getVersionDetail(algorithmId, versionId)
    if (response.data.status === 'success') {
      // 使用真实接口数据
      versionInfo.value = {
        version_name: response.data.data.version_name || '',
        description: response.data.data.description || '',
        status: response.data.data.status || 'unpublished',
        tags: Array.isArray(response.data.data.tags) ? response.data.data.tags : (response.data.data.tags ? [response.data.data.tags] : []),
        generation_time: response.data.data.generation_time || '',
        algorithm_script: response.data.data.algorithm_script || '',
        inherited_from: response.data.data.inherited_from || '',
        inherited_from_version_number: response.data.data.inherited_from_version_number || '',
        inherited_from_version_name: response.data.data.inherited_from_version_name || ''
      }
    } else {
      ElMessage.error('获取版本信息失败: ' + response.data.message)
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('获取版本信息失败: ' + (error.response?.data?.message || error.message))
  }
}

const fetchTags = async () => {
  try {
    const response = await algorithmAPI.getTags()
    if (response.data.status === 'success') {
      tagMap.value = response.data.data || []
    } else {
      console.warn('获取标签列表失败:', response.data.message)
    }
  } catch (error) {
    console.error('获取标签列表失败:', error)
  }
}

/* 新增：标签格式化函数（将ID转为文本，显示全部标签） */
const formatTags = () => {
  const tagIds = versionInfo.value.tags || []
  // 遍历标签ID，匹配对应的文本名称
  return tagIds.map(tagId => {
    const matchedTag = tagMap.value.find(item => item.id === tagId)
    return matchedTag ? matchedTag.name : `未知标签(${tagId})`
  })
}

const onEditVersion = () => {
  router.push(`/algorithms/${algorithmId}/versions/${versionId}/update`)
}



const onBackToList = () => {
  router.push(`/algorithms/${algorithmId}/versions`)
}


const downloadScript = () => {
  if (!versionInfo.value.algorithm_script) {
    ElMessage.warning('算法脚本内容为空，无法下载。')
    return
  }
  const blob = new Blob([versionInfo.value.algorithm_script], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${versionInfo.value.version_name || '算法'}.py`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

// 状态转换函数
const getStatusType = (status) => {
  switch (status) {
    case 'published':
      return 'success'
    case 'unpublished':
      return 'info'
    case 'archived':
      return 'warning'
    default:
      return 'info'
  }
}

// 格式化时间显示
const formatDateTime = (dateTimeStr) => {
  if (!dateTimeStr) return '未知'
  
  try {
    // 处理 ISO 8601 格式 (2025-09-13T16:00:30)
    const date = new Date(dateTimeStr)
    if (isNaN(date.getTime())) {
      // 如果不是有效日期，直接返回原字符串
      return dateTimeStr
    }
    
    // 格式化为 YYYY-MM-DD HH:mm:ss
    const year = date.getFullYear()
    const month = String(date.getMonth() + 1).padStart(2, '0')
    const day = String(date.getDate()).padStart(2, '0')
    const hours = String(date.getHours()).padStart(2, '0')
    const minutes = String(date.getMinutes()).padStart(2, '0')
    const seconds = String(date.getSeconds()).padStart(2, '0')
    
    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`
  } catch (error) {
    console.error('时间格式化错误:', error)
    return dateTimeStr
  }
}

// 格式化继承自字段显示
const getInheritedFromDisplay = () => {
  if (!versionInfo.value.inherited_from || versionInfo.value.inherited_from === '无') {
    return '无'
  }
  
  // 优先显示版本号，如果没有版本号则显示版本名称，最后显示ID
  if (versionInfo.value.inherited_from_version_number) {
    return versionInfo.value.inherited_from_version_number
  } else if (versionInfo.value.inherited_from_version_name) {
    return versionInfo.value.inherited_from_version_name
  } else {
    return versionInfo.value.inherited_from
  }
}

const getStatusText = (status) => {
  switch (status) {
    case 'published':
      return '已发布'
    case 'unpublished':
      return '未发布'
    default:
      return '未知'
  }
}

onMounted(() => {
  fetchAlgorithmInfo()
  fetchVersionInfo()
  fetchTags()
})
</script>

<style scoped>
.algorithm-version-detail {
  background-color: #f5f7fa;
  min-height: 100vh;
}

.main-container {
  padding: 20px;
}

.main-card {
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  background: #fff;
}

.breadcrumb {
  padding: 10px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.header-box {
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

/* 信息区域 */
.info-section,
.script-section,
.action-section {
  background: #fff;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.section-header {
  padding: 20px;
  border-bottom: 1px solid #ebeef5;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.section-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 500;
  color: #333;
}

.info-content,
.script-content {
  padding: 20px;
}

.info-row {
  display: flex;
  margin-bottom: 15px;
  align-items: center;
}

.info-label {
  width: 120px;
  font-weight: 500;
  color: #666;
  flex-shrink: 0;
}

.info-value {
  flex: 1;
  color: #333;
}

/* 新增：标签样式 */
.tag-container {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag-item {
  margin: 0;
  background-color: #f0f2f5;
}

.no-tag {
  color: #999;
  font-style: italic;
}

.script-content pre {
  background-color: #f9f9f9;
  padding: 15px;
  border-radius: 4px;
  overflow-x: auto;
  font-size: 14px;
  line-height: 1.6;
  margin: 0;
  border: 1px solid #e4e7ed;
}

.script-content pre code {
  font-family: 'Consolas', 'Monaco', 'Andale Mono', 'Ubuntu Mono', monospace;
  font-size: 14px;
  line-height: 1.6;
  color: #333;
}

.action-section {
  text-align: center;
  padding: 20px;
}

/* 弹窗表单提示文字 */
:deep(.form-tip) {
  color: #909399;
  font-size: 12px;
  margin-top: 5px;
}
</style>