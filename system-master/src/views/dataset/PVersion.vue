<template>
  <div class="ds-version-page">
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/processed' }">数据处理</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/processed' }">处理记录</el-breadcrumb-item>
          <el-breadcrumb-item>版本列表</el-breadcrumb-item>
        </el-breadcrumb>

        <div slot="header" class="header-box">
          <span class="title">{{ recordName }}-版本列表</span>
        </div>

        <!-- 查询 -->
        <div class="query-container">
          <el-form :inline="true" :model="queryForm" size="medium">
            <el-form-item label="版本名称">
              <el-input v-model="queryForm.name" placeholder="请输入" clearable style="width:220px" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleQuery">查询</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 新增仅跳转 -->
        <div class="action-bar">
          <div class="action-buttons">
            <el-button type="primary" @click="handleAddVersion">
              <el-icon><Plus /></el-icon> 新增
            </el-button>
          </div>
        </div>

        <!-- 表格 -->
        <el-table :data="versionList" stripe style="width: 100%">
          <el-table-column prop="pv_number" label="版本号" width="100" />
          <el-table-column prop="pv_name" label="版本名称" width="180" />
          <el-table-column prop="pv_description" label="版本描述" show-overflow-tooltip />
          <el-table-column label="处理方法" width="300">
            <template #default="{ row }">
              <div v-if="Array.isArray(row.mv_info) && row.mv_info.length">
                <el-tag
                  v-for="m in row.mv_info"
                  :key="m.mv_id"
                  type="primary"
                  effect="plain"
                  style="margin-right:4px"
                >
                  {{ m.mv_name }}
                </el-tag>
              </div>
              <span v-else>-</span>
            </template>
          </el-table-column>
          <el-table-column prop="create_time" label="创建时间" width="200" />
          <el-table-column prop="create_name" label="创建人" width="120" />
          <el-table-column label="操作" width="200" align="left">
            <template #default="{ row }">
              <div class="operation-buttons">
                <el-button type="text" size="small" @click="handleView(row)">查看</el-button>
                <el-button type="text" size="small" @click="openSaveDialog(row)">另存为数据集</el-button>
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
            :page-sizes="[10,20,50]"
            layout="total,sizes,prev,pager,next,jumper"
            background
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </el-card>
    </el-main>

    <!-- 查看详情 -->
    <el-dialog v-model="viewDialogVisible" title="版本详情" width="600px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="版本号">{{ viewDetail.pv_number }}</el-descriptions-item>
        <el-descriptions-item label="版本名称">{{ viewDetail.pv_name }}</el-descriptions-item>
        <el-descriptions-item label="版本描述">{{ viewDetail.pv_description }}</el-descriptions-item>

        <!-- 处理方法（修复后） -->
        <el-descriptions-item label="处理方法">
          <div v-if="Array.isArray(viewDetail.mv_info) && viewDetail.mv_info.length">
            <el-tag
              v-for="m in viewDetail.mv_info"
              :key="m.mv_id"
              type="primary"
              effect="plain"
              style="margin-right: 4px"
            >
              {{ m.mv_name }}
            </el-tag>
          </div>
          <span v-else>-</span>
        </el-descriptions-item>

        <el-descriptions-item label="创建人">{{ viewDetail.create_name }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ viewDetail.create_time }}</el-descriptions-item>
      </el-descriptions>

      <h4 style="margin-top: 20px; font-weight: 600;">运行结果</h4>
      <el-descriptions :column="1" border>
        <!-- 原始数据：适配 stats 存在/不存在、字段缺失的情况 -->
        <el-descriptions-item label="原始数据">
          <template v-if="viewDetail.pv_result?.raw_data">
            <!-- 1. 优先展示行列统计（如有） -->
            <span v-if="viewDetail.pv_result.raw_data.stats?.rows !== undefined && viewDetail.pv_result.raw_data.stats?.columns !== undefined">
              {{ viewDetail.pv_result.raw_data.stats.rows }} 行 × {{ viewDetail.pv_result.raw_data.stats.columns }} 列
            </span>
            <span v-else>-</span>

            <!-- 2. 展示文件类型 -->
            <span style="margin: 0 8px;">|</span>
            <span>类型：{{ viewDetail.pv_result.raw_data.file_type || '未知' }}</span>

            <!-- 3. 展示文件大小（如有） -->
            <span v-if="viewDetail.pv_result.raw_data.stats?.size_kb !== undefined" style="margin: 0 8px;">|</span>
            <span v-if="viewDetail.pv_result.raw_data.stats?.size_kb !== undefined">
              大小：{{ viewDetail.pv_result.raw_data.stats.size_kb.toFixed(1) }} KB
            </span>
          </template>
          <template v-else>-</template>
        </el-descriptions-item>

        <!-- 清洗后数据：同原始数据逻辑，保持一致性 -->
        <el-descriptions-item label="清洗后数据">
          <template v-if="viewDetail.pv_result?.cleaned_data">
            <!-- 1. 行列统计 -->
            <span v-if="viewDetail.pv_result.cleaned_data.stats?.rows !== undefined && viewDetail.pv_result.cleaned_data.stats?.columns !== undefined">
              {{ viewDetail.pv_result.cleaned_data.stats.rows }} 行 × {{ viewDetail.pv_result.cleaned_data.stats.columns }} 列
            </span>
            <span v-else>-</span>

            <!-- 2. 文件类型 -->
            <span style="margin: 0 8px;">|</span>
            <span>类型：{{ viewDetail.pv_result.cleaned_data.file_type || '未知' }}</span>

            <!-- 3. 文件大小 -->
            <span v-if="viewDetail.pv_result.cleaned_data.stats?.size_kb !== undefined" style="margin: 0 8px;">|</span>
            <span v-if="viewDetail.pv_result.cleaned_data.stats?.size_kb !== undefined">
              大小：{{ viewDetail.pv_result.cleaned_data.stats.size_kb.toFixed(1) }} KB
            </span>
          </template>
          <template v-else>-</template>
        </el-descriptions-item>

        <!-- 输出文件数：保持原逻辑，补充兜底 -->
        <el-descriptions-item label="输出文件数">
          {{ viewDetail.pv_result?.output_files || 0 }} 个
        </el-descriptions-item>
      </el-descriptions>

      <h4 style="margin-top: 20px;">配置文件</h4>
      <pre style="background: #f5f5f5; padding: 10px; font-size: 12px; overflow-x: auto;">{{ viewDetail.pv_yaml_file }}</pre>

      <template #footer>
        <el-button type="primary" @click="handleDownloadData">下载数据集</el-button>
      </template>
    </el-dialog>

    <!-- 另存为数据集（占位） -->
    <el-dialog v-model="saveDialogVisible" title="保存到数据集" width="420px">
      <el-form label-position="top" :model="saveForm" :rules="saveRules" ref="saveFormRef">
        <el-form-item label="存入数据集" prop="datasetId">
          <el-select 
            v-model="saveForm.datasetId" 
            placeholder="请选择数据集" 
            style="width: 100%"
          >
            <el-option 
              v-for="dataset in relatedDatasets" 
              :key="dataset.id" 
              :label="dataset.d_name" 
              :value="dataset.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="版本名称" prop="dvName">
          <el-input v-model="saveForm.dvName" placeholder="如 V1.0-处理后版本" />
        </el-form-item>
        <el-form-item label="版本描述" prop="dvDescription">
          <el-input v-model="saveForm.dvDescription" type="textarea" :rows="3" placeholder="本次变更说明" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="saveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmSave">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import TopNav from '@/components/train/TopNav.vue'
import { getVersionPage, getVersionDetail, getRelatedDatasets, saveAsDataset } from '@/api/pv'
import { Plus } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

const recordId = ref('')
const recordName = ref('')
const saveFormRef = ref(null)  // 表单校验引用
/* 查询 / 分页 */
const queryForm = reactive({ version_name: '' })
const pagination = reactive({ current: 1, pageSize: 10, total: 0 })
const versionList = ref([])

const loadTable = async () => {
  const res = await getVersionPage({
    processedId: recordId.value,
    name: queryForm.version_name,
    current: pagination.current,
    pageSize: pagination.pageSize
  })
  versionList.value = res.records
  pagination.total = res.total
}

/* 查看详情 */
const viewDialogVisible = ref(false)
const viewDetail = ref({})

const safeParse = (str) => {
  try {
    return typeof str === 'string' ? JSON.parse(str) : str
  } catch {
    return {}
  }
}

const handleView = async (row) => {
  const res = await getVersionDetail(row.id)
  // 解析 pv_result
  res.pv_result = safeParse(res.pv_result)

  viewDetail.value = res
  viewDialogVisible.value = true
}

// 关联的数据集列表
const relatedDatasets = ref([])
// 另存为数据集表单（修改后）
const saveForm = reactive({
  datasetId: '',        // 目标数据集ID
  dvName: '',           // 数据集版本名称
  dvDescription: '',    // 数据集版本描述
  pvId: ''              // 当前数据处理版本ID（从选中行获取）
})

const saveRules = reactive({
  datasetId: [{ required: true, message: '请选择存入的数据集', trigger: 'blur' }],
  dvName: [{ required: true, message: '请输入版本名称', trigger: 'blur' }, { max: 255, message: '名称长度不超过255个字符', trigger: 'blur' }],
  dvDescription: [{ max: 255, message: '描述长度不超过255个字符', trigger: 'blur' }]
})

/* 另存为数据集（占位） */
const saveDialogVisible = ref(false)
const savedDatasetIds = ref([])
const openSaveDialog = async (row) => {
  saveForm.pvId        = row.id
  saveForm.datasetId   = ''
  saveForm.dvName      = ''
  saveForm.dvDescription = ''
  saveFormRef.value?.resetFields()

  try {
    // 获取关联数据集列表
    const res = await getRelatedDatasets(recordId.value)
    if (res.code === 200) {
      relatedDatasets.value = res.data || []
      
      // 核心逻辑：兼容多种d_ids格式
      savedDatasetIds.value = formatDatasetIds(row.d_ids)
      
      if (relatedDatasets.value.length === 0) {
        ElMessage.warning('当前处理记录无关联数据集，无法保存')
        return
      }
      saveDialogVisible.value = true
    } else {
      ElMessage.error(res.msg || '获取数据集列表失败')
    }
  } catch (err) {
    ElMessage.error('获取数据集列表失败')
  }
}

const formatDatasetIds = (dIds) => {
  // 处理空值情况
  if (!dIds || dIds === '' || dIds === null) {
    return []
  }
  
  // 1. 如果是数组，直接转换为字符串数组
  if (Array.isArray(dIds)) {
    return dIds.map(id => String(id).trim())
  }
  
  // 2. 如果是字符串，判断是否包含逗号（多个ID）
  if (typeof dIds === 'string') {
    // 去除首尾空格
    const trimmed = dIds.trim()
    // 有逗号则分割，无逗号则直接作为单个ID
    return trimmed.includes(',') 
      ? trimmed.split(',').map(id => id.trim())
      : [trimmed]
  }
  
  // 3. 如果是数字（单个ID）
  if (typeof dIds === 'number') {
    return [String(dIds)]
  }
  
  // 其他未知类型
  return []
}

// 确认保存
const confirmSave = async () => {
  const valid = await saveFormRef.value.validate()
  if (!valid) return
  console.log("保存数据集",saveForm.datasetId);
  console.log("已经保存数据集",savedDatasetIds.value);
  
  /* 真正和库比对 */
  if (savedDatasetIds.value.includes(String(saveForm.datasetId))) {
    ElMessage.warning('该处理记录已保存到所选数据集，请勿重复保存')
    return
  }

  try {
    const createBy = '1'
    const createName = '颜暮凌'

    const res = await saveAsDataset({
      processed_id: recordId.value,
      dataset_id: saveForm.datasetId,
      dv_name: saveForm.dvName,
      dv_description: saveForm.dvDescription,
      pv_id: saveForm.pvId,
      create_by: createBy,
      create_name: createName
    })

    if (res.code === 200) {
      ElMessage.success('保存为数据集版本成功')
      // 记录已保存
      savedMap.add(savedKey)
      saveDialogVisible.value = false
    } else {
      ElMessage.error(res.msg || '保存失败')
    }
  } catch (err) {
    ElMessage.error('保存失败，请重试')
  }
}

/* 新增仅跳转 */
const handleAddVersion = () => {
  router.push({ path: '/dsRun', query: { processedId: recordId.value } })
}

/* 事件 */
/* 分页事件 */
const handleQuery = () => {
  pagination.current = 1;  // 重置到第一页
  loadTable();  // 重新加载表格数据
}

const handleReset = () => {
  queryForm.name = '';
  pagination.current = 1;
  loadTable();  // 重置后也需要重新加载数据
}
const handleSizeChange = (val) => {
  pagination.pageSize = val
}
const handleCurrentChange = (val) => {
  pagination.current = val
}

const handleDownloadData = () => {
  ElMessage.success('数据集下载开始（占位）')
}

onMounted(() => {
  recordId.value = route.query.p_id || ''
  recordName.value = route.query.p_name || '处理记录'
  if (!recordId.value) {
    ElMessage.error('缺少 processedId 参数')
    router.push('/processed')
    return
  }
  loadTable()
})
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
.action-bar {
  padding: 16px 20px;
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
}
.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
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
.pagination-container {
  padding: 16px 20px;
  display: flex;
  justify-content: flex-end;
}
.operation-buttons {
  display: flex;
  margin-left: -10px;
}
</style>