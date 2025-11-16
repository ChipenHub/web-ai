<template>
  <div class="algorithm-manage">
    <!-- 顶部导航栏 -->
    <TopNav />

    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
    <!-- 面包屑 -->
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/algorithm' }">算法</el-breadcrumb-item>
          <el-breadcrumb-item>算法管理</el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 卡片头部标题区域 -->
        <div slot="header" class="header-box">
          <span class="title">算法管理</span>
        </div>

        <!-- 搜索筛选区域 -->
        <div class="query-container">
          <el-form :model="query" inline>
            <el-form-item label="名称">
              <el-input
                v-model="query.name"
                placeholder="请输入"
                style="width: 200px;"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="onQuery">查询</el-button>
              <el-button @click="onReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 算法列表区域 -->
        <div class="algorithm-list-section">
          <div class="section-header">
            <h3>算法列表</h3>
            <el-button type="primary" @click="onCreate">+ 导入</el-button>
          </div>
          
          <el-table
            :data="algorithms"
            style="width: 100%"
            v-loading="loading"
          >
            <el-table-column type="selection" width="55" />
            <el-table-column prop="name" label="算法名称" min-width="120" />
            <el-table-column
              prop="description"
              label="算法描述"
              min-width="200"
              show-overflow-tooltip
            />
            <el-table-column prop="team" label="所属" width="150" />
            <el-table-column
              prop="tags"
              label="标签"
              min-width="150"  
            >
              <template #default="{ row }">
                <div class="tag-group" style="display: flex; gap: 4px; flex-wrap: wrap;">
                  <el-tag 
                    size="small" 
                    v-for="(tagId, index) in (row.tags || [])" 
                    :key="index"
                    style="margin-bottom: 4px;"
                  >
                    {{ getTagText([tagId]) }}
                  </el-tag>
                </div>
              </template>
            </el-table-column>
            <el-table-column
              prop="updated_at"
              label="更新时间"
              width="150"
            >
              <template #default="{ row }">
                {{ formatDate(row.updated_at || row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150" fixed="right">
              <template #default="{ row }">
                <el-button size="small" type="text" @click="onView(row)"
                  >查看</el-button
                >
                <el-button
                  size="small"
                  type="text"
                  @click="onDelete(row)"
                  >删除</el-button
                >
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 分页区域 -->
        <div class="pagination-section">
          <div class="pagination-info">
            共{{ total }}条记录 第{{ currentPage }}/{{ Math.ceil(total / pageSize) }}页
          </div>
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="total"
            layout="prev, pager, next"
            @current-change="onPageChange"
          />
          <div class="pagination-size">
            <el-select v-model="pageSize" @change="onPageSizeChange">
              <el-option label="10条/页" :value="10" />
              <el-option label="20条/页" :value="20" />
              <el-option label="50条/页" :value="50" />
            </el-select>
            <span class="jump-text">跳至</span>
            <el-input
              v-model="jumpPage"
              style="width: 60px; margin: 0 8px;"
              @keyup.enter="onJumpPage"
            />
            <span>页</span>
          </div>
        </div>
      </el-card>
    </el-main>

    <!-- 弹窗：新建算法表单 -->
    <el-dialog
      v-model="createAlgorithmDialogVisible"
      title="新建算法"
      width="700px"
      :close-on-click-modal="false"
    >
      <div class="modal-content">
        <div class="modal-body">
          <div class="form-section">
            <div class="form-item">
              <div class="form-label">算法名称</div>
              <el-input
                v-model="form.name"
                placeholder="请输入算法名称"
                class="form-input"
              />
            </div>

            <div class="form-item">
              <div class="form-label">算法描述</div>
              <el-input
                v-model="form.description"
                type="textarea"
                :rows="4"
                placeholder="请输入算法描述"
                class="form-textarea"
              />
            </div>

            <div class="form-item">
              <div class="form-label">标签</div>
              <div class="tag-select-container" style="flex: 1; display: flex; flex-direction: column; gap: 8px;">
                <el-select
                  v-model="form.tags"
                  placeholder="请选择标签（可多选）"
                  class="form-input"
                  multiple
                  collapse-tags
                  collapse-tags-tooltip
                >
                  <el-option
                    v-for="category in categories"
                    :key="category.id"
                    :label="category.name"
                    :value="category.id"
                  />
                </el-select>

                <div class="custom-tag-input" style="display: flex; gap: 8px; align-items: center;">
                  <el-input
                    v-model="customTagName"
                    placeholder="输入自定义标签名称"
                    style="flex: 1;"
                    @keyup.enter="handleCreateCustomTag"  
                  />
                  <el-button
                    type="primary"
                    size="small"
                    @click="handleCreateCustomTag"
                    :disabled="!customTagName.trim()"  
                  >
                    添加自定义标签
                  </el-button>
                </div>
              </div>
            </div>

            <!-- 所属类型选择 -->
            <div class="form-item">
              <div class="form-label">所属类型</div>
              <el-radio-group 
                v-model="form.ownerType" 
                @change="handleOwnerTypeChange"
                class="owner-type-radio"
              >
                <el-radio label="personal">个人</el-radio>
                <el-radio label="team">团队</el-radio>
              </el-radio-group>
            </div>

            <!-- 所属团队选择（仅团队类型显示） -->
            <div class="form-item" v-if="form.ownerType === 'team'">
              <div class="form-label">所属团队</div>
              <el-select 
                v-model="form.teamId" 
                placeholder="请选择团队" 
                class="form-input"
                clearable
              >
                <el-option
                  v-for="team in teams"
                  :key="team.id"
                  :label="team.name"
                  :value="team.id"
                />
              </el-select>
            </div>
          </div>

          <div class="upload-section">
          <div class="upload-icon">算法脚本</div>
          <el-upload
          ref="uploadRef"
          :auto-upload="false"
          :limit="1"
          :on-change="handleFileChange"
          :show-file-list="false"
          accept=".py,.js"
          class="file-upload"
        >
          <el-button class="select-file-btn">选择文件</el-button>
        </el-upload>
        <div class="file-status">
          {{ form.scriptFile ? form.scriptFile.name : '未选择文件' }}
        </div>
        <el-button
          v-if="form.scriptFile"
          class="delete-file-btn"
          type="text"
          @click="clearFile"
        >
          <i class="el-icon-delete">×</i>
        </el-button>
        </div>
        </div>

        <div class="modal-footer">
          <el-button class="cancel-btn" @click="onCancel">取消</el-button>
          <el-button class="confirm-btn" @click="onConfirm">确认</el-button>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import TopNav from '../components/train/TopNav.vue'
import { algorithmAPI } from '@/api/algorithm'

// 关键修复：声明uploadRef变量
const uploadRef = ref(null)
// 自定义标签相关
const customTagName = ref('')
const nextCustomTagId = ref(100)

// 模拟算法数据
const mockAlgorithms = [
{
    id: 1,
    name: '随机森林',
    description: '一种集成学习方法...',
    tags: [2,4],
    team:'个人',
    created_at: '2025-09-05 10:45:00',
    updated_at: '2025-09-05 10:45:00'
  },
  {
    id: 2,
    name: 'K均值聚类',
    description: '一种基于距离的无监督类算法',
    tags: [3],
    team:'个人',
    created_at: '2025-09-05 10:45:00',
    updated_at: '2025-09-05 10:45:00'
  },
  {
    id: 3,
    name: '线性回归',
    description: '建立数学模型，预测连续数值',
    tags: [1],
    team:'团队',
    created_at: '2025-09-06 10:45:00',
    updated_at: '2025-09-06 10:45:00'
  },
  {
    id: 4,
    name: '11',
    description: '',
    tags: [2],
    team:'团队',
    created_at: '2025-08-21 19:26:08',
    updated_at: '2025-08-21 19:26:22'
  }
]

// 模拟团队数据
const mockTeams = [
  { id: 1, name: '团队1' },
  { id: 2, name: '团队2' }
]

const router = useRouter()
const route = useRoute()

// 算法列表逻辑
const query = ref({ name: '' })
const algorithms = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const loading = ref(false)
const jumpPage = ref('')

// 获取算法列表
const fetchAlgorithms = async () => {
  loading.value = true
  try {
    const response = await algorithmAPI.getAlgorithms({
      name: query.value.name,
      page: currentPage.value,
      page_size: pageSize.value
    })
    
    if (response.data.status === 'success') {
      algorithms.value = response.data.data
      total.value = response.data.total
    } else {
      ElMessage.error(response.data.message || '获取算法列表失败')
      algorithms.value = []
      total.value = 0
    }
    } catch (error) {
      console.error('获取算法列表失败:', error)
      
      // 检查是否是网络错误
      if (error.message && error.message.includes('Network Error')) {
        console.log('检测到网络错误，使用模拟数据')
        ElMessage.warning('无法连接到服务器，使用模拟数据')
        
        // 使用模拟数据
        algorithms.value = [
          {
            id: 1,
            name: '随机森林',
            description: '一种集成学习方法...',
            tags: [2,4],
            team:'个人',
            created_at: '2025-09-05 10:45:00',
            updated_at: '2025-09-05 10:45:00'
          },
          {
            id: 2,
            name: 'K均值聚类',
            description: '一种基于距离的无监督类算法',
            tags: [3],
            team:'个人',
            created_at: '2025-09-05 10:45:00',
            updated_at: '2025-09-05 10:45:00'
          },
          {
            id: 3,
            name: '线性回归',
            description: '建立数学模型，预测连续数值',
            tags: [1],
            team:'团队',
            created_at: '2025-09-06 10:45:00',
            updated_at: '2025-09-06 10:45:00'
          },
          {
            id: 4,
            name: '11',
            description: '',
            tags: [2],
            team:'团队',
            created_at: '2025-08-21 19:26:08',
            updated_at: '2025-08-21 19:26:22'
          }
        ]
        total.value = algorithms.value.length
      } else {
        ElMessage.error('获取算法列表失败: ' + (error.response?.data?.message || error.message))
        algorithms.value = []
        total.value = 0
      }
    } finally {
    loading.value = false
  }
}

const onQuery = () => {
  currentPage.value = 1
  fetchAlgorithms()
}

const onReset = () => {
  query.value.name = ''
  currentPage.value = 1
  fetchAlgorithms()
}

const onView = (row) => {
  router.push(`/algorithms/${row.id}/versions`)
}

const onDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除算法"${row.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    const response = await algorithmAPI.deleteAlgorithm(row.id)
    
    if (response.data.status === 'success') {
      ElMessage.success('删除成功')
      fetchAlgorithms()
    } else {
      ElMessage.error(response.data.message || '删除失败')
    }
    } catch (error) {
      if (error !== 'cancel') {
        console.error('删除算法失败:', error)
        
        // 检查是否是网络错误
        if (error.message && error.message.includes('Network Error')) {
          ElMessage.warning('无法连接到服务器，无法执行删除操作')
        } else {
          ElMessage.error('删除失败: ' + (error.response?.data?.message || error.message))
        }
      }
    }
}

const onPageChange = (page) => {
  currentPage.value = page
  fetchAlgorithms()
}

const onPageSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  fetchAlgorithms()
}

const onJumpPage = () => {
  const page = parseInt(jumpPage.value)
  if (page && page > 0 && page <= Math.ceil(total.value / pageSize.value)) {
    currentPage.value = page
    fetchAlgorithms()
  } else {
    ElMessage.warning('请输入有效的页码')
  }
  jumpPage.value = ''
}

// 新建算法弹窗逻辑
const createAlgorithmDialogVisible = ref(false)

const form = reactive({
  name: '',
  description: '',
  tags: [],
  scriptFile: null,
  ownerType: 'personal',
  teamId: ''
})

const categories = ref([])
const teams = ref(mockTeams)

const handleCreateCustomTag = async () => {
  const tagName = customTagName.value.trim()
  if (!tagName) {
    ElMessage.warning('请输入自定义标签名称')
    return
  }
  
  // 检查本地是否已存在
  const isExist = categories.value.some(cat => cat.name === tagName)
  if (isExist) {
    ElMessage.info(`标签"${tagName}"已存在，请直接选择`)
    const existTag = categories.value.find(cat => cat.name === tagName)
    if (!form.tags.includes(existTag.id)) {
      form.tags.push(existTag.id)
    }
    customTagName.value = ''
    return
  }
  
  try {
    // 调用后端API创建标签
    const response = await fetch('/api/tags', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ name: tagName })
    })
    
    const result = await response.json()
    
    if (result.status === 'success') {
      // 添加到本地列表
      categories.value.unshift(result.data)
      form.tags.push(result.data.id)
      customTagName.value = ''
      ElMessage.success(`自定义标签"${tagName}"创建成功`)
    } else {
      ElMessage.error(result.message || '创建标签失败')
    }
  } catch (error) {
    console.error('创建标签失败:', error)
    
    // 检查是否是网络错误
    if (error.message && error.message.includes('Network Error')) {
      ElMessage.warning('无法连接到服务器，无法创建自定义标签')
    } else {
      ElMessage.error('创建标签失败: ' + (error.response?.data?.message || error.message))
    }
  }
}

const handleOwnerTypeChange = (type) => {
  if (type === 'personal') {
    form.teamId = ''
  }
}

const handleFileChange = (file, fileList) => {
  form.scriptFile = fileList.length > 0 ? fileList[0].raw : null;
};

const clearFile = () => {
  form.scriptFile = null;
  uploadRef.value.clearFiles();
  ElMessage.info('已删除文件');
};

// 读取文件内容的辅助函数
const readFileContent = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => resolve(e.target.result)
    reader.onerror = (e) => reject(e)
    reader.readAsText(file)
  })
};

const onConfirm = async () => {
  if (!form.name) {
    ElMessage.error('请输入算法名称')
    return
  }
  
  if (!form.scriptFile) {
    ElMessage.error('请选择脚本文件')
    return
  }
  
  if (form.ownerType === 'team' && !form.teamId) {
    ElMessage.error('请选择所属团队')
    return
  }

  if (form.tags.length === 0) {
    ElMessage.error('请至少选择或创建一个标签')
    return
  }

  try {
    // 读取文件内容
    const scriptContent = await readFileContent(form.scriptFile)
    
    // 准备API请求数据
    const requestData = {
      name: form.name,
      description: form.description,
      owner_type: form.ownerType,
      owner_id: form.ownerType === 'personal' ? 1 : parseInt(form.teamId), // 个人默认为1，团队使用teamId
      create_name: '当前用户', // 这里应该从用户状态获取
      create_by: 1, // 这里应该从用户状态获取
      tags: form.tags,
      algorithm_script: scriptContent,
      version_name: `${form.name}初始版本`,
      version_description: form.description
    }

    // 调用API创建算法
    const response = await algorithmAPI.createAlgorithm(requestData)
    
    if (response.data.status === 'success') {
      ElMessage.success('算法创建成功')
      createAlgorithmDialogVisible.value = false
      onCancel() // 重置表单
      fetchAlgorithms() // 刷新列表
    } else {
      ElMessage.error(response.data.message || '创建算法失败')
    }
    } catch (error) {
      console.error('创建算法失败:', error)
      
      // 检查是否是网络错误
      if (error.message && error.message.includes('Network Error')) {
        ElMessage.warning('无法连接到服务器，无法创建算法')
      } else {
        ElMessage.error('创建算法失败: ' + (error.response?.data?.message || error.message))
      }
    }
}

const onCancel = () => {
  createAlgorithmDialogVisible.value = false
  form.name = ''
  form.description = ''
  form.tags = []
  form.scriptFile = null
  form.ownerType = 'personal'
  form.teamId = ''
  customTagName.value = ''
}

const onCreate = () => {
  createAlgorithmDialogVisible.value = true
  fetchTags() // 打开弹窗时获取标签列表
}

// 获取标签列表
const fetchTags = async () => {
  try {
    const response = await fetch('/api/tags')
    const result = await response.json()
    
    if (result.status === 'success') {
      categories.value = result.data
    } else {
      console.error('获取标签失败:', result.message)
      // 使用默认标签作为备用
      categories.value = [
        { id: 1, name: '回归算法' },
        { id: 2, name: '分类算法' },
        { id: 3, name: '聚类算法' },
        { id: 4, name: '降维算法' }
      ]
    }
  } catch (error) {
    console.error('获取标签失败:', error)
    
    // 检查是否是网络错误
    if (error.message && error.message.includes('Network Error')) {
      ElMessage.warning('无法连接到服务器，使用默认标签')
    }
    
    // 使用默认标签作为备用
    categories.value = [
      { id: 1, name: '回归算法' },
      { id: 2, name: '分类算法' },
      { id: 3, name: '聚类算法' },
      { id: 4, name: '降维算法' }
    ]
  }
}

// 工具函数
const getTagText = (tagIds) => {
  if (!tagIds || !Array.isArray(tagIds)) return '未知'
  
  return tagIds.map(tagId => {
    const tag = categories.value.find(cat => cat.id === tagId)
    return tag ? tag.name : '未知'
  }).join('，')
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

// 初始化
onMounted(() => {
  fetchAlgorithms()
  fetchTags() // 获取标签列表
})
</script>

<style scoped>
/* 样式与之前保持一致 */
.algorithm-manage {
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

.query-container {
  padding: 20px;
  background: #fff;
  border-bottom: 1px solid #f0f0f0;
}

.algorithm-list-section {
  background: #fff;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-top: 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #ebeef5;
  background: #fff;
}
.section-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 500;
  color: #333;
}

.pagination-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #fff;
  border-top: 1px solid #ebeef5;
}
.pagination-info {
  color: #666;
  font-size: 14px;
}
.pagination-size {
  display: flex;
  align-items: center;
  gap: 10px;
}
.jump-text {
  color: #666;
  font-size: 14px;
}

:deep(.el-table) {
  border: none;
}
:deep(.el-table th) {
  background-color: #fafafa;
  color: #333;
  font-weight: 500;
}
:deep(.el-table td) {
  border-bottom: 1px solid #ebeef5;
}

:deep(.el-button--text) {
  padding: 0 8px;
}

.form-section {
  margin-bottom: 20px;
}
.delete-file-btn {
  margin-left: 10px;
  color: #ff4444;
  font-size: 14px;
  cursor: pointer;
}

.form-item {
  margin-bottom: 16px;
  display: flex;
  align-items: flex-start;
}

.form-label {
  width: 100px;
  line-height: 32px;
  text-align: right;
  margin-right: 16px;
  font-weight: 500;
}

.form-input {
  flex: 1;
  min-width: 0;
}

.form-textarea {
  flex: 1;
  min-width: 0;
  resize: vertical;
}

.upload-section {
  display: flex;
  align-items: center;
  border-radius: 4px;
  margin-top: 16px;
}

.upload-icon {
  width: 100px;
  line-height: 32px;
  text-align: right;
  margin-right: 16px;
  font-weight: 500;
}

.file-upload {
  margin-right: 16px;
}

.file-status {
  flex: 1;
  color: #666;
  font-size: 14px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}

.owner-type-radio {
  padding-top: 5px;
}

:deep(.owner-type-radio .el-radio) {
  margin-right: 20px;
}
.custom-tag-input :deep(.el-input) {
  width: 100%;
}
.tag-group :deep(.el-tag) {
  background-color: #f0f9eb;
  color: #4e9f3d;
  border-color: #d9f7be;
}
:deep(.el-select--multiple .el-tag) {
  margin-right: 4px;
}
</style>
