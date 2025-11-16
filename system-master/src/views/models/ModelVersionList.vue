<template>
  <div class="model-version-list">
    <!-- 顶部导航栏 -->
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">

        <!-- 面包屑 -->
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/model' }">模型</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/model' }">模型管理</el-breadcrumb-item>
          <el-breadcrumb-item>版本列表</el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 页面标题 -->
        <div slot="header" class="header-box">
          <span class="title">版本列表</span>
        </div>

        <!-- 搜索筛选区域 -->
        <div class="search-section">
          <el-form :model="searchForm" inline size="medium" class="query-form">
            <el-form-item label="名称">
              <el-input
                v-model="searchForm.name"
                placeholder="请输入版本名称"
                clearable
                style="width: 220px"
              />
            </el-form-item>
            <el-form-item label="状态">
              <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 120px">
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
            <div class="header-actions">
              <el-button type="primary" @click="onVersionCompare">
                版本对比
              </el-button>
            </div>
          </div>
          
          <el-table
            ref="tableRef"
            :data="versions"
            style="width: 100%"
            @selection-change="handleSelectionChange"
            :empty-text="loading ? '加载中...' : (filteredTotal === 0 ? '没有找到匹配的版本' : '暂无版本数据')"
            v-loading="loading"
            element-loading-text="加载中..."
            element-loading-spinner="el-icon-loading"
          >
            <el-table-column type="selection" width="55" />
            <el-table-column prop="version_number" label="版本号" width="80" class-name="version-number-column" />
            <el-table-column prop="version_name" label="版本名称" min-width="120" />
            <el-table-column prop="description" label="版本描述" min-width="200" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusType(row.status)">
                  {{ getStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_by" label="创建人" width="120">
              <template #default="{ row }">
                {{ row.created_by || '未知' }}
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="生成时间" width="150">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="180" fixed="right">
              <template #default="{ row }">
                <el-button size="small" type="text" @click="onViewVersion(row)">
                  查看
                </el-button>
                <!-- 动态按钮：发布 / 取消发布 -->
                <el-button
                  :type="row.status === 'unpublished' ? 'success' : 'warning'"
                  size="small"
                  @click="togglePublishStatus(row)"
                >
                  {{ row.status === 'unpublished' ? '发布' : '取消发布' }}
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 分页区域 -->
        <div class="pagination-section">
          <div class="pagination-info">
            共{{ filteredTotal }}条记录 第{{ currentPage }}/{{ Math.ceil(filteredTotal / pageSize) }}页
          </div>
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="filteredTotal"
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
              clearable
              placeholder="页码"
            />
            <span>页</span>
          </div>
        </div>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus' // 引入弹窗组件
import TopNav from '../../components/train/TopNav.vue'
import { modelAPI } from '../../api/model'

const router = useRouter()
const route = useRoute()

// 获取模型ID（从路由参数中获取）
const modelId = route.params.id

// 1. 基础响应式数据
const tableRef = ref(null) // 表格实例
const loading = ref(false) // 加载状态
const currentPage = ref(1) // 当前页码
const pageSize = ref(10) // 每页条数
const jumpPage = ref('') // 跳转页码输入
const selectedVersions = ref([]) // 选中的版本（用于对比）

// 2. 搜索表单数据（与搜索框绑定）
const searchForm = ref({
  name: '', // 版本名称搜索
  status: '' // 状态筛选（空=全部）
})

// 3. 版本数据存储
const allVersions = ref([]) // 所有版本数据（未筛选）
const versions = ref([]) // 分页后显示的版本数据
const filteredTotal = ref(0) // 筛选后的总条数

// 不再使用模拟数据，优先使用数据库数据

// 4. 筛选逻辑（根据搜索表单动态过滤）
const filteredVersions = computed(() => {
  return allVersions.value.filter(item => {
    // 名称筛选：模糊匹配（不区分大小写）
    const nameMatch = !searchForm.value.name 
      ? true 
      : item.version_name.toLowerCase().includes(searchForm.value.name.toLowerCase())
    
    // 状态筛选：精确匹配（空=全部）
    const statusMatch = !searchForm.value.status 
      ? true 
      : item.status === searchForm.value.status
    
    return nameMatch && statusMatch
  })
})

// 5. 分页逻辑（基于筛选后的数据）
const setPaginatedData = () => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  versions.value = filteredVersions.value.slice(start, end)
  filteredTotal.value = filteredVersions.value.length // 更新筛选后总条数
}

// 6. 获取版本列表（核心接口调用）
const fetchVersions = async () => {
  loading.value = true
  try {
    // 调用API获取该模型的所有版本
    const response = await modelAPI.getModelVersions(modelId)
    if (response.data.status === 'success') {
      // API成功：使用真实数据
      allVersions.value = response.data.data || []
      ElMessage.success('版本列表加载成功')
    } else {
      // API返回失败：显示错误信息，不使用模拟数据
      console.error('API返回失败:', response.data.message)
      allVersions.value = []
      ElMessage.error('获取版本列表失败: ' + response.data.message)
    }
  } catch (error) {
    // 网络错误：显示错误信息，不使用模拟数据
    console.error('获取版本列表失败:', error)
    allVersions.value = []
    ElMessage.error('获取版本列表失败: ' + (error.response?.data?.message || error.message))
  } finally {
    setPaginatedData() // 筛选+分页
    loading.value = false
  }
}

// 7. 搜索功能（触发筛选+重置页码）
const handleSearch = () => {
  currentPage.value = 1 // 搜索后默认回到第一页
  setPaginatedData() // 重新筛选并分页
}

// 8. 重置功能（清空搜索表单+重置页码）
const handleReset = () => {
  searchForm.value = { name: '', status: '' } // 清空搜索条件
  currentPage.value = 1 // 回到第一页
  setPaginatedData() // 重新加载全部数据
  ElMessage.info('已重置搜索条件')
}

// 9. 表格选择事件（用于版本对比）
const handleSelectionChange = (selected) => {
  selectedVersions.value = selected
}

// 10. 查看版本详情
const onViewVersion = (row) => {
  router.push({
    path: `/models/${modelId}/versions/${row.id}`,
    query: { versionName: row.version_name } // 携带版本名用于页面显示
  })
}

// 11. 版本对比（需选择2个及以上版本）
const onVersionCompare = () => {
  if (selectedVersions.value.length < 2) {
    ElMessage.warning('请至少选择2个版本进行对比')
    return
  }
  // 跳转到对比页面，携带选中的版本ID
  const versionIds = selectedVersions.value.map(v => v.id).join(',')
  router.push({
    path: `/models/${modelId}/versions/compare`,
    query: { versions: versionIds }
  })
}

// 12. 分页相关方法
const onPageChange = (page) => {
  currentPage.value = page
  setPaginatedData()
}

const onPageSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1 // 切换每页条数后回到第一页
  setPaginatedData()
}

const onJumpPage = () => {
  const targetPage = parseInt(jumpPage.value)
  const maxPage = Math.ceil(filteredTotal.value / pageSize.value)
  if (isNaN(targetPage) || targetPage < 1 || targetPage > maxPage) {
    ElMessage.warning(`请输入1-${maxPage}之间的有效页码`)
    return
  }
  currentPage.value = targetPage
  setPaginatedData()
  jumpPage.value = '' // 清空输入框
}

// 13. 状态格式转换（标签类型+文本）
const getStatusType = (status) => {
  const statusMap = {
    'published': 'success', // 已发布-绿色
    'unpublished': 'warning'// 未发布-黄色
  }
  return statusMap[status] || 'info'
}

const getStatusText = (status) => {
  const statusMap = {
    'published': '已发布',
    'unpublished': '未发布'
  }
  return statusMap[status] || status
}

// 14. 日期格式化
const formatDate = (dateStr) => {
  if (!dateStr) return '未知时间'
  
  try {
    // 直接使用Date构造函数解析ISO格式时间字符串
    const date = new Date(dateStr)
    
    // 检查日期是否有效
    if (isNaN(date.getTime())) {
      return '未知时间'
    }
    
    // 格式化为中文日期时间
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch (error) {
    console.error('时间格式化错误:', error, '原始时间:', dateStr)
    return '未知时间'
  }
}

/* 核心功能：切换发布状态（含确认弹窗+API调用） */
const togglePublishStatus = async (row) => {
  // 1. 计算目标状态和弹窗文案
  const newStatus = row.status === 'unpublished' ? 'published' : 'unpublished'
  const confirmTitle = newStatus === 'published' ? '确认发布' : '确认取消发布'
  const confirmContent = newStatus === 'published' 
    ? `确定要发布版本「${row.version_name}」吗？`
    : `确定要取消发布版本「${row.version_name}」吗？`

  try {
    // 2. 显示确认弹窗
    await ElMessageBox.confirm(
      confirmContent,
      confirmTitle,
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning', // 警告类型弹窗
        center: true // 弹窗内容居中
      }
    )

    // 3. 调用API更新状态
    loading.value = true // 显示加载状态
    try {
      // 调用真实API更新状态
      const response = await modelAPI.updateVersionStatus(modelId, row.id, newStatus)
      if (response.data.status === 'success') {
        // API成功：更新本地状态
        row.status = newStatus
        ElMessage.success(newStatus === 'published' ? '版本发布成功' : '版本取消发布成功')
      } else {
        throw new Error(response.data.message || '状态更新失败')
      }
    } catch (apiError) {
      // API失败：提示错误
      ElMessage.error(`操作失败：${apiError.response?.data?.message || apiError.message || '未知错误'}`)
    } finally {
      loading.value = false // 关闭加载状态
    }

  } catch (error) {
    // 4. 用户取消操作（不提示错误）
    if (error !== 'cancel') {
      ElMessage.error(`操作异常：${error.message || '请重试'}`)
    }
  }
}

// 15. 页面挂载时加载数据
onMounted(() => {
  fetchVersions()
})
</script>

<style scoped>
.model-version-list {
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

/* 面包屑样式 */
.breadcrumb {
  padding: 10px 20px;
  border-bottom: 1px solid #f0f0f0;
  margin-bottom: 0;
}

/* 页面标题样式 */
.header-box {
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

/* 搜索区域样式 */
.search-section {
  padding: 20px;
  background: #fff;
  border-bottom: 1px solid #f0f0f0;
}

.query-form {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap; /* 适配小屏幕，防止溢出 */
}

/* 列表区域样式 */
.version-list-section {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
  background: #fff;
}

.section-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.header-actions {
  display: flex;
  gap: 12px;
}

/* 表格样式优化 */
:deep(.el-table) {
  border: none;
}

:deep(.el-table th) {
  background-color: #fafafa;
  color: #333;
  font-weight: 600;
  height: 50px;
}

:deep(.el-table td) {
  border-bottom: 1px solid #f0f0f0;
  height: 48px;
  vertical-align: middle; /* 单元格内容垂直居中 */
}

:deep(.el-table__empty-text) {
  color: #999;
  font-size: 14px;
  padding: 40px 0; /* 增加空状态区域高度，提升体验 */
}

/* 表格操作按钮样式 */
:deep(.el-button--text) {
  color: #409eff;
}

:deep(.el-button--text:hover) {
  color: #66b1ff;
  background-color: rgba(64, 158, 255, 0.05);
}

/* 状态标签样式 */
:deep(.el-tag--success) {
  background-color: #f0f9eb;
  color: #4e9f3d;
  border-color: #d9f7be;
}

:deep(.el-tag--warning) {
  background-color: #fff8e6;
  color: #e6a700;
  border-color: #ffe58f;
}

/* 分页区域样式 */
.pagination-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-top: 1px solid #f0f0f0;
  background: #fff;
  flex-wrap: wrap; /* 适配小屏幕，分页组件换行显示 */
  gap: 12px;
}

.pagination-info {
  color: #666;
  font-size: 14px;
}

.pagination-size {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
}

.jump-text {
  color: #666;
}

/* 弹窗样式优化（全局作用域，需用:deep()） */
:deep(.el-message-box__title) {
  font-size: 16px;
  font-weight: 600;
}

:deep(.el-message-box__content) {
  font-size: 14px;
  color: #666;
  margin: 16px 0;
  line-height: 1.5;
}

:deep(.el-message-box__btns) {
  display: flex;
  justify-content: center;
  gap: 12px;
}

:deep(.el-button--warning) {
  background-color: #ff9f43;
  border-color: #ff9f43;
}

:deep(.el-button--warning:hover) {
  background-color: #ffb86c;
  border-color: #ffb86c;
}

/* 响应式适配（小屏幕） */
@media (max-width: 768px) {
  .main-container {
    padding: 10px;
  }

  .query-form {
    gap: 8px;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .header-actions {
    width: 100%;
    justify-content: flex-end;
  }

  .pagination-section {
    flex-direction: column;
    align-items: flex-start;
  }

  .pagination-info,
  .pagination-size {
    width: 100%;
  }

  :deep(.el-pagination) {
    width: 100%;
    justify-content: center;
  }
}

/* 加载状态优化 */
:deep(.el-loading-mask) {
  background-color: rgba(255, 255, 255, 0.8);
}

:deep(.el-loading-spinner) {
  top: 40%;
}
</style>