<template>
  <div class="algorithm-version-detail">
    <!-- 顶部导航栏 -->
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <!-- 页面标题 -->
        <div class="page-title">
          <h2>{{ versionInfo.name }}版本详情</h2>
        </div>

        <!-- 版本信息卡片 -->
        <div class="info-card">
          <div class="info-grid">
            <div class="info-item">
              <label>生成时间:</label>
              <span>{{ getDisplayTime(versionInfo) }}</span>
            </div>

            <div class="info-item">
              <label>继承关系:</label>
              <span>{{ versionInfo.parent_version || '无' }}</span>
            </div>
            <div class="info-item">
                <label>使用的算法:</label>
                <span class="clickable" @click="showAlgorithmDetails = !showAlgorithmDetails">
                  {{ versionInfo.algorithm_name || versionInfo.algorithm || '未知' }}
                </span>
              </div>
              <div v-if="showAlgorithmDetails" class="info-item details-card">
                <div class="details-content">
                  <pre>{{ algorithmDetails }}</pre>
                </div>
              </div>

              <div class="info-item">
                <label>使用的数据:</label>
                <span class="clickable" @click="showDataDetails = !showDataDetails">
                  {{ versionInfo.dataset_name || versionInfo.dataset || '未知' }}
                </span>
              </div>
              <div v-if="showDataDetails" class="info-item details-card">
                <div class="details-content">
                  <pre>{{ dataDetails }}</pre>
                </div>
              </div>
            <div class="info-item">
              <label>模型文件:</label>
              <span>{{ getDisplayFilePath(versionInfo.file_path || versionInfo.model_file) }}</span>
            </div>
            <div class="info-item">
              <label>指标:</label>
              <div class="accuracy-display">
                <span class="accuracy-value">{{ getDisplayAccuracy(versionInfo.accuracy_metrics) }}</span>
              </div>
            </div>
            
            <!-- 详细指标显示 -->
            <div v-if="showDetailedMetrics && hasDetailedMetrics(versionInfo.accuracy_metrics)" class="info-item detailed-metrics">
              <label></label>
              <div class="metrics-details">
                <pre>{{ JSON.stringify(parseMetrics(versionInfo.accuracy_metrics), null, 2) }}</pre>
              </div>
            </div>
          </div>
        </div>
        <!-- 关闭按钮 -->
        <div class="close-button">
          <el-button @click="goBack">
            <i class="el-icon-close"></i>
            返回列表
          </el-button>
        </div>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { modelAPI } from '../../api/model'

const route = useRoute()
const router = useRouter()

// 响应式数据
const versionInfo = ref({})
const showDetailedMetrics = ref(false)
//
const showAlgorithmDetails = ref(false)
const showDataDetails = ref(false)
const algorithmDetails = ref('这是算法的展示。')
const dataDetails = ref('这是数据集的展示。')

// 计算属性
const modelId = computed(() => route.params.id)
const versionId = computed(() => route.params.versionId)

// 获取版本详情
const fetchVersionDetail = async () => {
  try {
    const response = await modelAPI.getVersionDetail(modelId.value, versionId.value)
    if (response.data.status === 'success') {
      // 映射后端数据到前端期望的字段名
      const backendData = response.data.data
      versionInfo.value = {
        id: backendData.id,
        name: backendData.version_name || backendData.model_name,
        version_number: backendData.version_number,
        version_description: backendData.version_description,
        status: backendData.version_status,
        file_path: Array.isArray(backendData.version_file_path) 
          ? backendData.version_file_path[0] 
          : backendData.version_file_path,
        model_file: Array.isArray(backendData.version_file_path) 
          ? backendData.version_file_path[0] 
          : backendData.version_file_path,
        create_time: backendData.create_time,
        update_time: backendData.update_time,
        created_at: backendData.create_time,
        created_by: backendData.create_name,
        model_name: backendData.model_name,
        model_description: backendData.model_description,
        team: backendData.team,
        owner_id: backendData.owner_id,
        // 设置默认值
        parent_version: null,
        algorithm_name: '未知',
        algorithm: '未知',
        dataset_name: '未知',
        dataset: '未知',
        accuracy_metrics: '未知'
      }
    } else {
      ElMessage.error('获取模型版本详情失败: ' + response.data.message)
    }
  } catch (error) {
    console.error('获取模型版本详情失败:', error)
    ElMessage.error('获取模型版本详情失败: ' + (error.response?.data?.message || error.message))
  }
}


// 处理文件路径显示，只显示后五层
const getDisplayFilePath = (filePath) => {
  if (!filePath) return '未知'
  
  // 将路径按分隔符分割
  const parts = filePath.split(/[\\/]/).filter(part => part.trim() !== '')
  
  // 如果路径少于等于5层，直接返回
  if (parts.length <= 5) {
    return filePath
  }
  
  // 取后5层，用省略号表示前面的路径
  const lastFiveParts = parts.slice(-5)
  return '.../' + lastFiveParts.join('/')
}

// 设置模拟数据
const setMockData = () => {
  versionInfo.value = {
    name: 'v1.1',
    created_at: new Date().toISOString(),
    parent_version: 'v1.0',
    algorithm_name: '随机森林',
    dataset_name: 'MNIST数据集',
    model_type: '分类模型',
    file_path: 'F:/mlplateform/backend/app/models/versions/1/model.pkl',
    accuracy_metrics: '准确率: 95.2%',
    parameters: 'n_estimators: 100, max_depth: 10'
  }
}

// const viewDataFields = async () => {
//   try {
//     const response = await modelAPI.getDataFields(modelId.value, versionId.value)
//     if (response.data.status === 'success') {
//       dataFields.value = response.data.data.fields || []
//       dataFieldsDialogVisible.value = true
//     } else {
//       ElMessage.error('获取数据字段失败: ' + response.data.message)
//     }
//   } catch (error) {
//     console.error('获取数据字段失败:', error)
//     ElMessage.error('获取数据字段失败: ' + (error.response?.data?.message || error.message))
//     // 显示模拟数据
//     dataFields.value = [
//       { field_name: 'feature1', field_type: 'float', description: '特征1', required: true },
//       { field_name: 'feature2', field_type: 'float', description: '特征2', required: true },
//       { field_name: 'feature3', field_type: 'int', description: '特征3', required: false },
//       { field_name: 'label', field_type: 'int', description: '标签', required: true }
//     ]
//     dataFieldsDialogVisible.value = true
//   }
// }

// 关闭对话框
const handleClose = (done) => {
  done()
}

// 返回上一页
const goBack = () => {
  router.go(-1)
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

// 获取显示时间
const getDisplayTime = (version) => {
  if (version.creation_time) {
    return formatDate(version.creation_time)
  }
  return formatDate(version.created_at)
}

// 获取显示准确率
const getDisplayAccuracy = (metrics) => {
  if (!metrics) return '未知'
  
  // 如果是字符串，尝试解析
  if (typeof metrics === 'string') {
    // 尝试解析JSON格式
    try {
      const parsed = JSON.parse(metrics)
      if (parsed && typeof parsed === 'object') {
        return formatAccuracyFromObject(parsed)
      }
    } catch (e) {
      // 如果不是JSON，尝试正则匹配
      const match = metrics.match(/准确率: (\d+\.\d+)%/)
      if (match && match[1]) {
        return `准确率: ${match[1]}%`
      }
      return metrics
    }
  }
  
  // 如果是对象，直接处理
  if (typeof metrics === 'object' && metrics !== null) {
    return formatAccuracyFromObject(metrics)
  }
  
  return metrics
}

// 从对象中格式化准确率信息
const formatAccuracyFromObject = (metricsObj) => {
  if (!metricsObj) return '未知'
  
  // 处理MLflow格式的准确率数据
  if (metricsObj.raw_content) {
    // 解析raw_content中的准确率数值
    const rawParts = metricsObj.raw_content.split(' ')
    if (rawParts.length >= 2) {
      const accuracyValue = parseFloat(rawParts[1])
      if (!isNaN(accuracyValue)) {
        return `准确率: ${(accuracyValue * 100).toFixed(2)}%`
      }
    }
  }
  
  // 处理标准格式的准确率数据
  if (metricsObj.accuracy !== undefined) {
    const accuracy = parseFloat(metricsObj.accuracy)
    if (!isNaN(accuracy)) {
      return `准确率: ${(accuracy * 100).toFixed(2)}%`
    }
  }
  
  // 处理formatted字段
  if (metricsObj.formatted) {
    return `准确率: ${metricsObj.formatted}`
  }
  
  // 处理latest字段
  if (metricsObj.latest && metricsObj.latest.formatted) {
    return `准确率: ${metricsObj.latest.formatted}`
  }
  
  // 如果有其他指标，显示所有指标
  const allMetrics = []
  if (metricsObj.precision !== undefined) allMetrics.push(`精确率: ${(parseFloat(metricsObj.precision) * 100).toFixed(2)}%`)
  if (metricsObj.recall !== undefined) allMetrics.push(`召回率: ${(parseFloat(metricsObj.recall) * 100).toFixed(2)}%`)
  if (metricsObj.f1 !== undefined) allMetrics.push(`F1分数: ${(parseFloat(metricsObj.f1) * 100).toFixed(2)}%`)
  if (metricsObj.auc !== undefined) allMetrics.push(`AUC: ${parseFloat(metricsObj.auc).toFixed(4)}`)
  if (metricsObj.rmse !== undefined) allMetrics.push(`RMSE: ${parseFloat(metricsObj.rmse).toFixed(4)}`)
  if (metricsObj.mae !== undefined) allMetrics.push(`MAE: ${parseFloat(metricsObj.mae).toFixed(4)}`)
  
  if (allMetrics.length > 0) {
    return allMetrics.join(', ')
  }
  
  // 如果都没有，返回原始数据的字符串表示
  return JSON.stringify(metricsObj, null, 2)
}

// 检查是否有详细指标数据
const hasDetailedMetrics = (metrics) => {
  if (!metrics) return false
  
  if (typeof metrics === 'string') {
    try {
      const parsed = JSON.parse(metrics)
      return parsed && typeof parsed === 'object' && Object.keys(parsed).length > 1
    } catch (e) {
      return false
    }
  }
  
  return typeof metrics === 'object' && metrics !== null && Object.keys(metrics).length > 1
}

// 解析指标数据
const parseMetrics = (metrics) => {
  if (!metrics) return {}
  
  if (typeof metrics === 'string') {
    try {
      return JSON.parse(metrics)
    } catch (e) {
      return { raw: metrics }
    }
  }
  
  return metrics
}

onMounted(() => {
  fetchVersionDetail()
})
</script>

<style scoped>
.version-detail-container {
  padding: 20px;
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
}

.breadcrumb-section {
  background-color: #e6f3ff;
  padding: 15px 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.details-card {
  margin-top: 10px;
  padding: 15px;
  background-color: #f8f9fa;
  border: 1px solid #e9ecef;
  border-radius: 4px;
}

.details-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.5;
}

.info-item .clickable {
  cursor: pointer;
  color: #409eff;
}

.page-title {
  margin-bottom: 20px;
}

.page-title h2 {
  color: #303133;
  margin: 0;
  font-size: 24px;
  font-weight: 600;
}

.info-card {
  background-color: white;
  border-radius: 8px;
  padding: 30px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.info-grid {
  display: grid;
  grid-template-columns: 1fr; /* 修改为单列 */
  gap: 20px;
}

.info-item {
  display: flex;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #ebeef5;
}

.info-item:last-child {
  border-bottom: none;
}

.info-item label {
  font-weight: 600;
  color: #606266;
  min-width: 100px;
  margin-right: 15px;
}

.info-item span {
  color: #303133;
  flex: 1;
}

.action-buttons {
  display: flex;
  gap: 15px;
  margin-bottom: 20px;
}

.action-buttons .el-button {
  padding: 12px 20px;
  font-size: 14px;
}

.close-button {
  display: flex;
  justify-content: flex-end;
}

.close-button .el-button {
  padding: 12px 24px;
  font-size: 14px;
}

.script-content {
  background-color: #f8f9fa;
  border: 1px solid #e9ecef;
  border-radius: 4px;
  padding: 15px;
  max-height: 400px;
  overflow-y: auto;
}

.script-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.5;
}

.data-fields-content {
  max-height: 400px;
  overflow-y: auto;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}

.accuracy-display {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
}

.accuracy-value {
  color: #303133;
  font-weight: 500;
}

.toggle-metrics-btn {
  padding: 4px 8px;
  font-size: 12px;
  color: #409eff;
}

.detailed-metrics {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed #e4e7ed;
}

.metrics-details {
  background-color: #f8f9fa;
  border: 1px solid #e9ecef;
  border-radius: 4px;
  padding: 15px;
  max-height: 200px;
  overflow-y: auto;
}

.metrics-details pre {
  margin: 0;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.4;
  color: #606266;
}
</style>