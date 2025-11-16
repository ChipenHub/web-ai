<template>
  <div class="ds-version-page">
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/dataset' }">数据</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/dataset' }">数据管理</el-breadcrumb-item>
          <el-breadcrumb-item>版本列表</el-breadcrumb-item>
        </el-breadcrumb>

        <div slot="header" class="header-box">
          <span class="title">{{ datasetName }}-版本列表</span>
        </div>

        <!-- 查询区 -->
        <div class="query-container">
          <el-form :inline="true" :model="queryForm" size="medium">
            <el-form-item label="名称">
              <el-input v-model="queryForm.dv_name" placeholder="请输入版本名称" clearable style="width: 220px" />
            </el-form-item>
            <el-form-item label="状态">
              <el-select v-model="queryForm.dv_status" clearable placeholder="全部" style="width: 120px">
                <el-option label="已发布" value="已发布" />
                <el-option label="未发布" value="未发布" />
                <el-option label="已销毁" value="已销毁" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleQuery">查询</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 操作区 -->
        <div class="action-bar">
          <div class="action-buttons" style="text-align: right;">
            <el-button type="primary" size="medium" @click="handleAdd">
              <el-icon><Plus /></el-icon> 新增
            </el-button>
            <el-button type="danger" size="medium" :disabled="selected.length === 0" @click="handleBatchDestroy">
              删除
            </el-button>
          </div>
        </div>

        <!-- 表格 -->
        <el-table
          :data="tableData"
          stripe
          style="width: 100%"
          @selection-change="handleSelectionChange"
        >
          <!-- 复选框列：已销毁的行禁止勾选 -->
          <el-table-column type="selection" width="50" :selectable="canSelect" />
          <el-table-column prop="dv_number" label="版本号" width="100" />
          <el-table-column prop="dv_name" label="版本名称" width="180" />
          <el-table-column prop="dv_description" label="版本描述" show-overflow-tooltip />
          <el-table-column prop="dv_status" label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusTagType(row.dv_status)">{{ row.dv_status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="create_name" label="创建人" width="120" />
          <el-table-column prop="create_time" label="创建时间" width="200" />
          <el-table-column label="操作" width="180" align="left">
            <template #default="{ row }">
              <div class="operation-buttons">
                <el-button type="text" size="small" @click="handleView(row)">查看</el-button>
                <el-button v-if="row.dv_status === '未发布'" type="text" size="small" @click="handlePublish(row)">发布</el-button>
                <el-button v-if="row.dv_status === '已发布'" type="text" size="small" @click="handleUnpublish(row)">取消发布</el-button>
              </div>
              </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="pagination-container">
          <el-pagination
            v-model:current-page="pagination.current"
            v-model:page-size="pagination.pageSize"
            :total="pagination.total"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            background
            @size-change="loadData"
            @current-change="loadData"
          />
        </div>
      </el-card>
    </el-main>

    <!-- 详情弹窗 -->
    <!-- 详情弹窗 -->
    <el-dialog v-model="viewVisible" title="版本详情" width="600px">
      <!-- 1. 版本基本信息（独立的 el-descriptions） -->
      <el-descriptions :column="1" border>
        <el-descriptions-item label="版本号">{{ detail.dv_number }}</el-descriptions-item>
        <el-descriptions-item label="版本名称">{{ detail.dv_name }}</el-descriptions-item>
        <el-descriptions-item label="版本描述">{{ detail.dv_description }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusTagType(detail.dv_status)">{{ detail.dv_status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建人">{{ detail.create_name }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ detail.create_time }}</el-descriptions-item>
      </el-descriptions>

      <!-- 2. 运行结果（独立的 el-descriptions，与上级平级，不嵌套） -->
      <h4 style="margin-top: 20px; font-weight: 600;">运行结果</h4>
      <el-descriptions :column="1" border style="margin-top: 10px;">
        <!-- 原始数据 -->
        <el-descriptions-item label="原始数据">
          <template v-if="detail.pv_result?.raw_data">
            <span v-if="detail.pv_result.raw_data.stats?.rows !== undefined && detail.pv_result.raw_data.stats?.columns !== undefined">
              {{ detail.pv_result.raw_data.stats.rows }} 行 × {{ detail.pv_result.raw_data.stats.columns }} 列
            </span>
            <span v-else>-</span>
            <span style="margin: 0 8px;">|</span>
            <span>类型：{{ detail.pv_result.raw_data.file_type || '未知' }}</span>
            <span v-if="detail.pv_result.raw_data.stats?.size_kb !== undefined" style="margin: 0 8px;">|</span>
            <span v-if="detail.pv_result.raw_data.stats?.size_kb !== undefined">
              大小：{{ detail.pv_result.raw_data.stats.size_kb.toFixed(1) }} KB
            </span>
          </template>
          <template v-else>-</template>
        </el-descriptions-item>

        <!-- 清洗后数据 -->
        <el-descriptions-item label="清洗后数据">
          <template v-if="detail.pv_result?.cleaned_data">
            <span v-if="detail.pv_result.cleaned_data.stats?.rows !== undefined && detail.pv_result.cleaned_data.stats?.columns !== undefined">
              {{ detail.pv_result.cleaned_data.stats.rows }} 行 × {{ detail.pv_result.cleaned_data.stats.columns }} 列
            </span>
            <span v-else>-</span>
            <span style="margin: 0 8px;">|</span>
            <span>类型：{{ detail.pv_result.cleaned_data.file_type || '未知' }}</span>
            <span v-if="detail.pv_result.cleaned_data.stats?.size_kb !== undefined" style="margin: 0 8px;">|</span>
            <span v-if="detail.pv_result.cleaned_data.stats?.size_kb !== undefined">
              大小：{{ detail.pv_result.cleaned_data.stats.size_kb.toFixed(1) }} KB
            </span>
          </template>
          <template v-else>-</template>
        </el-descriptions-item>

        <!-- 输出文件数（修复原 detail.value 错误） -->
        <el-descriptions-item label="输出文件数">
          {{ detail.pv_result?.output_files || 0 }} 个
        </el-descriptions-item>
      </el-descriptions>

      <!-- 3. 配置文件（独立的 el-descriptions，与前两者平级） -->
      <h4 style="margin-top: 20px; font-weight: 600;">配置文件</h4>
      <el-descriptions :column="1" border style="margin-top: 10px;">
        <el-descriptions-item label="配置内容">
          <pre style="background: #f5f5f5; padding: 10px; font-size: 12px; overflow-x: auto; max-height: 200px;">{{ detail.pv_yaml_file || '无配置文件' }}</pre>
        </el-descriptions-item>
      </el-descriptions>

      <!-- 弹窗底部按钮 -->
      <template #footer>
        <el-button v-if="detail.dv_status !== '已销毁'" type="primary" @click="handleDownload(detail)">下载数据文件</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import TopNav from '@/components/train/TopNav.vue'
import { Plus } from '@element-plus/icons-vue'
import {
  getVersionPage,
  togglePublish,
  batchDestroy,
  getVersionDetail,
  downloadDataFile
} from '@/api/dv'

const route = useRoute()
const router = useRouter()
const datasetId   = ref(route.query.datasetId)
const datasetName = ref(route.query.datasetName || '数据集')
// 行级勾选控制：已销毁返回 false 即可禁止选中
const canSelect = (row) => row.dv_status !== '已销毁'

/* ---------- 表格 ---------- */
const tableData = ref([])
const selected  = ref([])
const pagination = reactive({ current: 1, pageSize: 10, total: 0 })
const queryForm  = reactive({ dv_name: '', dv_status: '' })

const loadData = async () => {
  try {
    const res = await getVersionPage({
      datasetId: datasetId.value,
      current: pagination.current,
      size: pagination.pageSize,
      ...queryForm
    })
    tableData.value = res.data.records
    pagination.total = res.data.total
  } catch (e) {
    ElMessage.error(e?.msg || '加载失败')
  }
}
onMounted(loadData)

const handleQuery = () => { pagination.current = 1; loadData() }
const handleReset = () => {
  queryForm.dv_name = ''
  queryForm.dv_status = ''
  handleQuery()
}
const handleSelectionChange = val => (selected.value = val)

/* ---------- 新增：仅跳转 ---------- */
const handleAdd = () => router.push('/processed')

/* ---------- 发布 / 取消发布 ---------- */
const handlePublish = async row => {
  try {
    await togglePublish({ id: row.id, publish: true })
    ElMessage.success('发布成功')
    loadData()
  } catch (e) {
    ElMessage.error(e?.msg || '发布失败')
  }
}
const handleUnpublish = async row => {
  try {
    await togglePublish({ id: row.id, publish: false })
    ElMessage.success('取消发布成功')
    loadData()
  } catch (e) {
    ElMessage.error(e?.msg || '操作失败')
  }
}

/* ---------- 批量销毁 ---------- */
const handleBatchDestroy = () => {
  if (selected.value.length === 0) return
  ElMessageBox.confirm(`确认删除选中的 ${selected.value.length} 条数据？`, '提示')
    .then(async () => {
      await batchDestroy(selected.value.map(v => v.id))
      ElMessage.success('操作成功')
      loadData()
    })
    .catch(() => {})
}

/* ---------- 查看详情 ---------- */
const viewVisible = ref(false)
const detail = ref({})
const handleView = async row => {
  try {
    const res = await getVersionDetail(row.id)
    const data = res.data 
    
    if (data.pv_result) {
      try {
        data.pv_result = JSON.parse(data.pv_result) 
      } catch (parseErr) {
        data.pv_result = {}; 
      }
    }
    detail.value = data 
    viewVisible.value = true
  } catch (e) {
    ElMessage.error(e?.msg || '获取详情失败')
    console.error('详情加载错误：', e)
  }
}
/* ---------- 下载 ---------- */
const handleDownload = async (row) => {
  const blob = await downloadDataFile(row.dv_file_path)
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${row.dv_name}.csv`
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('开始下载数据文件')
}

const downloadScript = () => ElMessage.success('脚本下载开发中...')

/* ---------- tag 颜色 ---------- */
const getStatusTagType = s => {
  switch (s) {
    case '已发布': return 'success'
    case '未发布': return 'info'
    case '已销毁': return 'danger'
    default: return 'warning'
  }
}
</script>

<style scoped>
.ds-version-page {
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
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
}
.action-bar {
  padding: 16px 20px;
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
}
.pagination-container {
  padding: 16px 20px;
  display: flex;
  justify-content: flex-end;
}
.operation-buttons {
  display: flex;
  margin-left: -10px;
}
.delete-btn {
  color: #ff4d4f;
}
</style>