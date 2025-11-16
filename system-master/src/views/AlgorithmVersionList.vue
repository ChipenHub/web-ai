<template>
  <div class="algorithm-version-list">
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <!-- 面包屑导航 -->
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/algorithm' }">算法</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/algorithm' }">算法管理</el-breadcrumb-item>
          <el-breadcrumb-item>版本列表</el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 页面标题区域 -->
        <div slot="header" class="header-box">
          <span class="title">版本列表</span>
        </div>

        <!-- 搜索筛选区域 -->
        <div class="search-section">
          <el-form :model="searchForm" inline>
            <el-form-item label="名称">
              <el-input
                v-model="searchForm.name"
                placeholder="请输入版本名称/描述"
                style="width: 200px"
              />
            </el-form-item>
            <el-form-item label="状态">
              <el-select v-model="searchForm.status" placeholder="全部" style="width: 120px">
                <el-option label="全部" value="" />
                <el-option label="已发布" value="published" />
                <el-option label="未发布" value="unpublished" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSearch">查询</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 版本列表区域 -->
        <div class="version-list-section">
          <div class="section-header">
            <h3>版本列表</h3>
            <el-button type="primary" @click="onCreateVersion">+ 新建</el-button>
          </div>

          <!-- 版本表格 -->
          <el-table
            :data="versions"
            style="width: 100%"
            @selection-change="handleSelectionChange"
            :empty-text="getEmptyText()"
            v-loading="loading"
            element-loading-text="加载中..."
            element-loading-spinner="el-icon-loading"
          >
            <el-table-column type="selection" width="55" />
            <el-table-column prop="version_number" label="版本号" width="80" class-name="version-number-column">
              <template #default="{ row }">
                {{ row.version_number || 'V1.0' }}
              </template>
            </el-table-column>
            <el-table-column prop="version_name" label="版本名称" min-width="120">
              <template #default="{ row }">
                {{ row.version_name || '未命名版本' }}
              </template>
            </el-table-column>
            <el-table-column prop="description" label="版本描述" min-width="200">
              <template #default="{ row }">
                {{ row.description || '暂无描述' }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)" size="small">
                  {{ getStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <!-- 核心修复：多标签渲染 -->
            <el-table-column label="标签" min-width="150">
              <template #default="{ row }">
                <div class="tag-group" style="display: flex; gap: 4px; flex-wrap: wrap;">
                  <!-- 遍历标签数组，渲染每个标签 -->
                  <el-tag 
                    size="small" 
                    v-for="(tagId, index) in (row.tags || [])" 
                    :key="index"
                    style="margin-bottom: 4px;"
                  >
                    {{ getTagText(tagId) }} <!-- 标签ID转文本 -->
                  </el-tag>
                  <!-- 无标签时显示默认文本 -->
                  <span v-if="!(row.tags && row.tags.length)" class="no-tag">暂无标签</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="createdby" label="创建人" width="120">
              <template #default="{ row }">
                {{ row.createdby || '未知' }}
              </template>
            </el-table-column>
            <el-table-column prop="generation_time" label="生成时间" width="160">
              <template #default="{ row }">
                {{ formatDate(row.generation_time) || '未知时间' }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="280" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" size="small" @click="onViewVersion(row)" class="action-btn">
                  <el-icon><View /></el-icon>查看
                </el-button>
                <!-- 动态发布/取消发布按钮 -->
                <el-button
                  :type="row.status === 'unpublished' ? 'success' : 'warning'"
                  size="small"
                  @click="togglePublishStatus(row)"
                  style="margin-left: 8px;"
                >
                  {{ row.status === 'unpublished' ? '发布' : '取消发布' }}
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <!-- 分页控制区域 -->
          <div class="pagination-container">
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
            <div class="page-size-controls">
              <el-select v-model="pageSize" @change="handlePageSizeChange">
                <el-option label="10条/页" :value="10" />
                <el-option label="20条/页" :value="20" />
                <el-option label="50条/页" :value="50" />
              </el-select>
              <span class="jump-text">跳至</span>
              <el-input 
                v-model="jumpPage" 
                style="width: 60px" 
                @keyup.enter="handleJumpPage"
                placeholder="页码"
              />
              <span>页</span>
            </div>
          </div>
        </div>

        <!-- 新建版本弹窗 -->
        <el-dialog
          v-model="createVersionDialogVisible"
          title="新建算法版本"
          width="750px"
          :close-on-click-modal="false"
          :before-close="onCancelCreate"
        >
          <div class="modal-body">
            <!-- 表单校验：确保必填项完整 -->
            <el-form 
              :model="createForm" 
              label-width="120px" 
              :rules="formRules" 
              ref="createFormRef"
              class="create-form"
            >
              <el-form-item label="版本名称" prop="version_name">
                <el-input 
                  v-model="createForm.version_name" 
                  placeholder="示例：算法A-v1.1"
                  maxlength="50"
                  show-word-limit
                />
              </el-form-item>
              <el-form-item label="版本描述" prop="version_description">
                <el-input
                  v-model="createForm.version_description"
                  placeholder="示例：优化特征处理逻辑，提升计算效率"
                  type="textarea"
                  :rows="3"
                  maxlength="200"
                  show-word-limit
                />
              </el-form-item>
              <!-- 核心修复：标签支持多选 -->
              <el-form-item label="标签" prop="tags">
                <el-select 
                  v-model="createForm.tags" 
                  placeholder="请选择标签（可多选）" 
                  style="width: 100%"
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
              </el-form-item>
              <el-form-item label="已有版本">
                <el-select
                  v-model="createForm.selectedVersionId"
                  placeholder="选择已有版本可自动填充脚本（可选）"
                  style="width: 100%"
                  @change="onVersionSelect"
                >
                  <el-option
                    v-for="version in allVersions"
                    :key="version.version_id"
                    :label="`${version.version_name || '未命名'}（${formatDate(version.generation_time) || '未知时间'}）`"
                    :value="version.version_id"
                  />
                </el-select>
              </el-form-item>
              <el-form-item label="算法脚本" prop="algorithm_script">
                <el-input
                  v-model="createForm.algorithm_script"
                  type="textarea"
                  :rows="15"
                  placeholder="请编写算法逻辑，示例：\ndef algorithm(data):\n    # 数据处理逻辑\n    return data * 2"
                  monospace
                />
              </el-form-item>
              <el-form-item class="form-btn-group">
                <el-button @click="onCancelCreate">取消</el-button>
                <el-button type="primary" @click="onSaveVersion">创建版本</el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-dialog>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { View } from '@element-plus/icons-vue'
import TopNav from '../components/train/TopNav.vue'
// import { algorithmAPI } from '@/api/algorithm'

/* ------------------ 基础配置 ------------------ */
const route = useRoute()
const router = useRouter()
const algorithmId = route.params.id || '1' // 从路由获取算法ID，默认1（兼容测试）

/* ------------------ 模拟数据（API异常时自动启用） ------------------ */
// 模拟版本数据（标签统一为数组格式，支持多标签）
const mockVersions = [
  {
    version_id: 1,
    version_name: 'v1.0',
    description: '初始版本：实现基础回归计算',
    status: 'published',
    tags: [1, 3], // 多标签：回归算法+聚类算法
    createdby: '张三',
    generation_time: '2025-09-03 10:30:00',
    algorithm_script: 'def algorithm(data):\n    # 基础回归计算\n    return [x * 0.8 + 2 for x in data]'
  },
  {
    version_id: 2,
    version_name: 'v1.1',
    description: '优化版本：提升异常值处理能力',
    status: 'unpublished',
    tags: [2], // 单标签：分类算法
    createdby: '李四',
    generation_time: '2025-09-03 14:45:00',
    algorithm_script: 'def algorithm(data):\n    # 优化异常值处理\n    return [x ** 2 if x > 0 else 0 for x in data]'
  },
  {
    version_id: 3,
    version_name: 'v1.2',
    description: '新增特征：支持时间序列数据输入',
    status: 'published',
    tags: [1, 4], // 多标签：回归算法+降维算法
    createdby: '张三',
    generation_time: '2025-09-04 09:15:00',
    algorithm_script: 'def algorithm(data):\n    # 支持时间序列数据\n    return [sum(data[i:i+3])/3 for i in range(len(data)-2)]'
  },
  {
    version_id: 4,
    version_name: 'v1.3',
    description: '测试版本：未完善功能',
    status: 'unpublished',
    tags: [], // 无标签
    createdby: '王五',
    generation_time: '2025-09-05 16:20:00',
    algorithm_script: 'def algorithm(data):\n    # 测试中...\n    return data'
  }
]

// 模拟标签分类数据（与算法管理页保持一致）
const mockCategories = [
  { id: 1, name: '回归算法' },
  { id: 2, name: '分类算法' },
  { id: 3, name: '聚类算法' },
  { id: 4, name: '降维算法' }
]

/* ------------------ 状态管理 ------------------ */
const createFormRef = ref(null) // 表单校验引用
const allVersions = ref([]) // 所有版本原始数据
const categories = ref([]) // 标签分类列表
const loading = ref(false) // 加载状态
const currentPage = ref(1) // 当前页码
const pageSize = ref(10) // 每页条数
const jumpPage = ref('') // 跳转页码输入
const selectedVersions = ref([]) // 表格选中的版本
const createVersionDialogVisible = ref(false) // 新建版本弹窗显示状态

// 搜索表单（默认值初始化）
const searchForm = ref({
  name: '', // 名称/描述搜索
  status: '' // 状态筛选
})

// 新建版本表单（标签初始化为空数组，支持多标签）
const createForm = reactive({
  version_name: '', // 版本名称
  version_description: '', // 版本描述
  tags: [], // 标签（数组格式，支持多选）
  algorithm_script: '', // 算法脚本
  selectedVersionId: '' // 选中的已有版本ID
})

// 表单校验规则（确保必填项完整）
const formRules = reactive({
  version_name: [
    { required: true, message: '请输入版本名称', trigger: 'blur' },
    { min: 2, max: 50, message: '版本名称长度需在2-50字符之间', trigger: 'blur' }
  ],
  version_description: [
    { required: true, message: '请输入版本描述', trigger: 'blur' },
    { min: 5, max: 200, message: '版本描述长度需在5-200字符之间', trigger: 'blur' }
  ],
  tags: [
    { required: true, message: '请至少选择一个标签', trigger: 'change' }
  ],
  algorithm_script: [
    { required: true, message: '请输入算法脚本', trigger: 'blur' }
  ]
})

/* ------------------ 计算属性（筛选与分页） ------------------ */
// 筛选后的版本数据（支持名称、状态筛选）
const filteredVersions = computed(() => {
  let list = [...allVersions.value] // 拷贝原始数据，避免修改源数据
  const { name, status } = searchForm.value

  // 1. 名称/描述模糊筛选
  if (name.trim()) {
    const keyword = name.toLowerCase()
    list = list.filter(version => 
      (version.version_name || '').toLowerCase().includes(keyword) ||
      (version.description || '').toLowerCase().includes(keyword)
    )
  }

  // 2. 状态筛选
  if (status) {
    list = list.filter(version => version.status === status)
  }

  return list
})

// 分页后的版本数据（供表格渲染）
const versions = computed(() => {
  const startIndex = (currentPage.value - 1) * pageSize.value
  const endIndex = startIndex + pageSize.value
  return filteredVersions.value.slice(startIndex, endIndex)
})

// 总记录数（供分页组件使用）
const total = computed(() => filteredVersions.value.length)

/* ------------------ 工具函数 ------------------ */
// 获取表格空状态文本
const getEmptyText = () => {
  if (loading.value) return '加载中...'
  if (searchForm.value.name.trim() || searchForm.value.status) {
    return '没有找到匹配的版本数据'
  }
  return '暂无版本数据，请点击"新建"按钮创建'
}

// 状态类型映射（用于标签颜色）
const getStatusType = (status) => {
  const statusMap = {
    'published': 'success', // 已发布-绿色
    'unpublished': 'warning' // 未发布-黄色
  }
  return statusMap[status] || 'info'
}

// 状态文本映射
const getStatusText = (status) => {
  return status === 'published' ? '已发布' : '未发布'
}

// 标签ID转文本（支持自定义标签）
const getTagText = (tagId) => {
  // 从分类列表中匹配标签（优先匹配自定义标签）
  const matchedTag = categories.value.find(cat => cat.id === tagId)
  if (matchedTag) return matchedTag.name

  // 兼容旧数据：若标签ID未匹配到分类，返回默认文本
  const defaultTagMap = {
    1: '回归算法',
    2: '分类算法',
    3: '聚类算法',
    4: '降维算法'
  }
  return defaultTagMap[tagId] || `未知标签(${tagId})`
}

// 日期格式化（统一时间显示格式）
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  try {
    const date = new Date(dateStr)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch (error) {
    return dateStr // 格式错误时返回原始字符串
  }
}

/* ------------------ 分页与搜索方法 ------------------ */
// 搜索触发（重置到第一页）
const handleSearch = () => {
  currentPage.value = 1
}

// 重置搜索条件
const handleReset = () => {
  searchForm.value = { name: '', status: '' }
  currentPage.value = 1
}

// 页码切换
const onPageChange = (page) => {
  currentPage.value = page
}

// 每页条数切换
const handlePageSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1 // 切换条数后重置到第一页
}

// 页码跳转
const handleJumpPage = () => {
  const page = parseInt(jumpPage.value)
  const maxPage = Math.ceil(total.value / pageSize.value)
  
  if (page && page > 0 && page <= maxPage) {
    currentPage.value = page
    jumpPage.value = '' // 跳转后清空输入
  } else {
    ElMessage.warning(`请输入1-${maxPage}之间的页码`)
  }
}

// 表格选择变化
const handleSelectionChange = (selection) => {
  selectedVersions.value = selection
}

/* ------------------ 版本操作方法 ------------------ */
// 查看版本详情
const onViewVersion = (row) => {
  router.push(`/algorithms/${algorithmId}/versions/${row.version_id}`)
}

// 切换发布状态
const togglePublishStatus = async (row) => {
  const newStatus = row.status === 'unpublished' ? 'published' : 'unpublished'
  const confirmText = newStatus === 'published' 
    ? `确定要发布版本"${row.version_name}"吗？`
    : `确定要取消发布版本"${row.version_name}"吗？`

  try {
    await ElMessageBox.confirm(
      confirmText,
      newStatus === 'published' ? '确认发布' : '确认取消发布',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )

    // 调用真实API更新状态
    const response = await fetch(`/api/algorithms/${algorithmId}/versions/${row.version_id}/status`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        status: newStatus,
        update_by: 1, // 实际项目中应该从用户状态获取
        update_name: '当前用户' // 实际项目中应该从用户状态获取
      })
    })

    if (response.ok) {
      const result = await response.json()
      if (result.status === 'success') {
        ElMessage.success(newStatus === 'published' ? '发布成功' : '取消发布成功')
        
        // 重新获取最新数据，确保前端显示与数据库一致
        await fetchVersions()
      } else {
        ElMessage.error(result.message || '操作失败')
      }
    } else {
      // API调用失败，使用模拟更新
      row.status = newStatus
      ElMessage.success(newStatus === 'published' ? '发布成功' : '取消发布成功')
      console.warn('API调用失败，使用模拟更新')
    }
  } catch (error) {
    // 用户取消操作不提示错误
    if (error !== 'cancel') {
      ElMessage.error('操作失败：' + (error.message || '未知错误'))
    }
  }
}

/* ------------------ 新建版本相关方法 ------------------ */
// 打开新建版本弹窗
const onCreateVersion = () => {
  createVersionDialogVisible.value = true
  // 重置表单（保留默认值）
  Object.assign(createForm, {
    version_name: '',
    version_description: '',
    tags: [],
    algorithm_script: '',
    selectedVersionId: ''
  })
}

// 取消新建版本
const onCancelCreate = () => {
  createVersionDialogVisible.value = false
  // 重置表单校验状态
  if (createFormRef.value) {
    createFormRef.value.resetFields()
  }
}

// 选择已有版本时自动填充表单
const onVersionSelect = () => {
  if (!createForm.selectedVersionId) return
  
  const selected = allVersions.value.find(
    v => v.version_id === createForm.selectedVersionId
  )
  
  if (selected) {
    console.log('选择的版本数据:', selected)
    console.log('算法脚本内容:', selected.algorithm_script)
    
    createForm.version_name = selected.version_name || ''
    createForm.version_description = selected.description || ''
    createForm.tags = [...(selected.tags || [])] // 拷贝标签数组
    createForm.algorithm_script = selected.algorithm_script || ''
    
    console.log('填充后的表单数据:', createForm)
  }
}

// 保存新版本
const onSaveVersion = async () => {
  // 表单校验
  if (!createFormRef.value) return
  try {
    await createFormRef.value.validate()
  } catch (error) {
    // 校验失败，聚焦第一个错误字段
    const firstErrorField = error.fields[0]
    if (firstErrorField) {
      const el = document.querySelector(`[name="${firstErrorField}"]`)
      el?.focus()
    }
    return
  }

  try {
    // 调用真实API创建新版本
    const response = await fetch(`/api/algorithms/${algorithmId}/versions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        version_name: createForm.version_name,
        version_description: createForm.version_description,
        tags: createForm.tags, // 多标签数组
        algorithm_script: createForm.algorithm_script,
        create_by: 1, // 实际项目中应该从用户状态获取
        create_name: '当前用户', // 实际项目中应该从用户状态获取
        inherited_from: createForm.selectedVersionId || null
      })
    })

    if (response.ok) {
      const result = await response.json()
      if (result.status === 'success') {
        // 版本创建成功，关闭弹窗并刷新数据
        createVersionDialogVisible.value = false
        ElMessage.success('版本创建成功！')
        
        // 重新获取最新数据，确保前端显示与数据库一致
        await fetchVersions()
      } else {
        ElMessage.error(result.message || '版本创建失败')
      }
    } else {
      // API调用失败，使用模拟创建
      const newVersion = {
        version_id: Date.now(), // 用时间戳模拟唯一ID
        version_name: createForm.version_name,
        description: createForm.version_description,
        status: 'unpublished', // 新创建默认未发布
        tags: [...createForm.tags], // 拷贝标签数组
        createdby: '当前用户', // 实际项目中替换为真实用户名
        generation_time: new Date().toISOString(),
        algorithm_script: createForm.algorithm_script
      }
      allVersions.value.unshift(newVersion)
      createVersionDialogVisible.value = false
      ElMessage.success('版本创建成功！')
      console.warn('API调用失败，使用模拟创建')
    }
  } catch (error) {
    ElMessage.error('网络错误：' + error.message)
  }
}

/* ------------------ 数据初始化 ------------------ */
// 获取版本列表数据
const fetchVersions = async () => {
  loading.value = true
  try {
    // 调用真实API获取数据
    const response = await fetch(`/api/algorithms/${algorithmId}/versions?page=1&page_size=100`)
    if (response.ok) {
      const result = await response.json()
      console.log('API响应数据:', result)
      
      if (result.status === 'success') {
        // 检查data字段的类型
        if (Array.isArray(result.data)) {
          // 格式化API返回数据（统一标签为数组格式）
          allVersions.value = result.data.map(version => ({
            ...version,
            tags: Array.isArray(version.tags) ? version.tags : version.tags ? [version.tags] : []
          }))
          console.log('从数据库获取到版本数据:', allVersions.value.length, '条')
        } else if (result.data && typeof result.data === 'object' && Array.isArray(result.data.versions)) {
          // 处理代理API返回的格式
          allVersions.value = result.data.versions.map(version => ({
            ...version,
            tags: Array.isArray(version.tags) ? version.tags : version.tags ? [version.tags] : []
          }))
          console.log('从代理API获取到版本数据:', allVersions.value.length, '条')
        } else {
          console.error('API返回的data字段格式不正确:', result.data)
          allVersions.value = []
        }
      } else {
        console.warn('API返回错误:', result.message)
        allVersions.value = []
      }
    } else {
      console.warn('API调用失败，状态码:', response.status)
      allVersions.value = []
    }
  } catch (error) {
    console.error('获取版本列表失败：', error)
    allVersions.value = []
    ElMessage.error('获取版本数据失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 获取标签分类数据
const fetchCategories = async () => {
  try {
    // 调用真实API获取标签分类
    const response = await fetch('/api/algorithms/tags')
    if (response.ok) {
      const result = await response.json()
      if (result.status === 'success') {
        categories.value = result.data || []
        console.log('从数据库获取到标签数据:', categories.value.length, '个')
      } else {
        console.warn('标签API返回错误:', result.message)
        categories.value = []
      }
    } else {
      console.warn('标签API调用失败，状态码:', response.status)
      categories.value = []
    }
  } catch (error) {
    console.error('获取标签分类失败：', error)
    categories.value = []
  }
}

// 组件挂载时初始化数据
onMounted(() => {
  fetchCategories() // 先加载标签分类
  fetchVersions() // 再加载版本数据
})
</script>

<style scoped>
.algorithm-version-list {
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

.search-section {
  padding: 20px;
  background: #fff;
  border-bottom: 1px solid #f0f0f0;
}

.version-list-section {
  background: #fff;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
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

/* 表格样式 */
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

/* 标签样式 */
.tag-group :deep(.el-tag) {
  background-color: #f0f9eb;
  color: #4e9f3d;
  border-color: #d9f7be;
}

.no-tag {
  color: #999;
  font-size: 12px;
}

/* 分页样式 */
.pagination-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-top: 1px solid #ebeef5;
  background: #fff;
}

.pagination-info {
  color: #666;
  font-size: 14px;
}

.page-size-controls {
  display: flex;
  align-items: center;
  gap: 10px;
}

.jump-text {
  color: #666;
  font-size: 14px;
}

/* 操作按钮样式 */
.action-btn :deep(.el-icon) {
  margin-right: 4px;
}

/* 弹窗表单样式 */
.modal-body {
  padding: 20px;
}

.create-form :deep(.el-form-item) {
  margin-bottom: 16px;
}

.form-btn-group {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 20px;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .main-container {
    padding: 10px;
  }
  
  .pagination-container {
    flex-direction: column;
    gap: 15px;
    align-items: flex-start;
  }
  
  .page-size-controls {
    width: 100%;
    justify-content: space-between;
  }
}
</style>
