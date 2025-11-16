<template>
  <div class="dataset-page">
    <!-- 顶部黑色菜单栏 -->
    <TopNav />

    <!-- 主体内容 -->
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <!-- 面包屑 -->
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/dataset' }">数据</el-breadcrumb-item>
          <el-breadcrumb-item>数据管理</el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 卡片头部标题区域 -->
        <div slot="header" class="header-box">
          <span class="title">数据管理</span>
        </div>

        <!-- 查询区 - 与标题分离 -->
        <div class="query-container">
          <el-form :inline="true" :model="queryForm" size="medium" class="query-form">
            <el-form-item label="名称">
              <el-input
                v-model="queryForm.name"
                placeholder="请输入"
                clearable
                style="width: 220px"
              />
            </el-form-item>
            
            <el-form-item label="状态">
              <el-select v-model="queryForm.status" clearable placeholder="全部" style="width: 120px">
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

        <!-- 操作区 - 按钮靠右 -->
        <div class="action-bar">
          <div class="action-buttons">
            <el-button type="primary" size="medium" @click="handleAdd">
              + 新增
            </el-button>
          </div>
        </div>

        <!-- 表格区域 -->
        <el-table
          :data="pageData"
          stripe
          style="width: 100%; margin-top: 16px"
          class="dataset-table"
        >
          <el-table-column type="selection" width="50" />
          <el-table-column prop="name" label="数据集名称" width="200" />
          <el-table-column prop="desc" label="数据集描述" show-overflow-tooltip />
          <el-table-column prop="ownerType" label="所属" width="150"></el-table-column>
          <el-table-column prop="status" label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusTagType(row.status)">
                {{ row.status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createTime" label="创建时间" width="200" />
          <el-table-column label="操作" width="150" align="left">
            <template #default="{ row }">
              <div class="operation-buttons">
                <el-button type="text" size="small" @click="handleView(row)">
                  查看
                </el-button>
                <el-button
                  v-if="row.status !== '已销毁'"
                  type="text"
                  size="small"
                  @click="handleDelete(row)"
                  class="delete-btn"
                >
                  删除
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页区域 - 靠右显示 -->
        <div class="pagination-container">
          <el-pagination
            v-model:current-page="pagination.current"
            v-model:page-size="pagination.pageSize"
            :total="pagination.total"
            :page-sizes="[5, 10, 20, 50]"
            layout="total, sizes, prev, pager, next, jumper"
            background
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </el-card>
    </el-main>

    <!-- 新增弹窗 -->
    <el-dialog v-model="addDialogVisible" title="新建数据集" width="680px">
      <el-divider style="margin-top: 5px; padding-top: 10px;" />
      <el-form
        :model="addForm"
        ref="addFormRef"
        label-width="130px"
        :rules="addRules"
        style="margin: 0 auto; width: 90%"
      >
        <el-form-item label="数据集名称" prop="name">
          <el-input v-model="addForm.name" placeholder="请输入数据集名称" />
        </el-form-item>

        <el-form-item label="数据集描述" prop="desc">
          <el-input
            v-model="addForm.desc"
            type="textarea"
            :rows="3"
            placeholder="请输入数据集描述"
          />
        </el-form-item>

        <el-form-item label="数据集版本名称" prop="versionName">
          <el-input v-model="addForm.versionName" placeholder="请输入数据集版本名称" />
        </el-form-item>

        <el-form-item label="数据集版本描述" prop="versionDesc">
          <el-input
            v-model="addForm.versionDesc"
            type="textarea"
            :rows="3"
            placeholder="请输入数据集版本描述"
          />
        </el-form-item>

        <el-form-item label="所属类型" prop="ownerType">
          <el-radio-group v-model="addForm.ownerType" @change="handleOwnerTypeChange">
            <el-radio label="个人">个人</el-radio>
            <el-radio label="团队">团队</el-radio>
          </el-radio-group>
        </el-form-item>

        <el-form-item
          label="所属团队"
          prop="teamId"
          v-if="addForm.ownerType === 'team'"
        >
          <el-select v-model="addForm.teamId" placeholder="请选择团队" clearable>
            <el-option
              v-for="team in teams"
              :key="team.id"
              :label="team.name"
              :value="team.id"
            />
          </el-select>
        </el-form-item>

        <!-- 文件上传 -->
        <el-form-item label="上传文件" prop="files">
          <el-upload
            ref="uploadRef"
            class="upload-area"
            drag
            multiple
            action="/api/dataset/upload"
            accept=".csv,.xls,.xlsx,.txt"
            :file-list="addForm.files"
            :auto-upload="false"
            :limit="10"
            :on-exceed="handleExceed"
            :on-change="fileChange"
            :on-remove="fileRemove"
            :on-success="handleUploadSuccess"
            :on-error="handleUploadError"
          >
            <i class="el-icon-upload" />
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击选择</em>
            </div>
          </el-upload>
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="addDialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="uploading" @click="handleAddConfirm">
            确认
          </el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 编辑弹窗已删除 -->
  </div>
</template>

<script setup>
import { reactive, ref, onMounted, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import { addDataset, getDatasetPage, destroyDataset } from '@/api/dataset'
import TopNav from '@/components/train/TopNav.vue'

const router = useRouter()
const uploadRef = ref(null)
const addFormRef = ref(null)
/* 查询 */
const queryForm = reactive({ name: '', status: '' })
const pagination = reactive({ current: 1, pageSize: 5, total: 0 })
const pageData = ref([])

const loadData = async () => {
  const params = { ...queryForm, current: pagination.current, pageSize: pagination.pageSize }
  const { data } = await getDatasetPage(params)
  pagination.total = data.total
  pageData.value = data.list
}
const handleQuery = () => {
  pagination.current = 1
  loadData()
}
const handleReset = () => {
  Object.assign(queryForm, { name: '', status: '' })
  pagination.current = 1
  loadData()
}
const handleSizeChange = (val) => {
  pagination.pageSize = val
  loadData()
}
const handleCurrentChange = (val) => {
  pagination.current = val
  loadData()
}

/* 新增 */
const addDialogVisible = ref(false)
const addRef = ref(null)
const uploading = ref(false)
const teams = ref([{ id: 't1', name: '数据分析师团队' }, { id: 't2', name: '算法研发团队' }, { id: 't3', name: '产品设计团队' }, { id: 't4', name: '市场运营团队' }])
const addForm = reactive({
  name: '',
  desc: '',
  ownerType: '个人',
  teamId: '',
  versionName: '',
  versionDesc: '',
  files: []
})
const addRules = {
  name: [{ required: true, message: '请输入数据集名称', trigger: 'blur' }],
  desc: [{ required: true, message: '请输入描述', trigger: 'blur' }],
  versionName: [{ required: true, message: '请输入版本名称', trigger: 'blur' }],
  versionDesc: [{ required: true, message: '请输入版本描述', trigger: 'blur' }],
  ownerType: [{ required: true, message: '请选择所属类型', trigger: 'change' }],
  teamId: [{ required: true, message: '请选择团队', trigger: 'change' }],
  files: [
          {
            validator: (_, val, cb) =>
              val && val.length ? cb() : cb(new Error('至少上传一个文件')),
            trigger: 'change'
          }
        ]
}

/* 打开弹窗时重置 */
const handleAdd = () => {
  addDialogVisible.value = true
  nextTick(() => {
    addFormRef.value.resetFields()
    uploadRef.value?.clearFiles()
  })
}

const ownerTypeChange = () => {
  if (addForm.ownerType === 'personal') addForm.teamId = ''
}
const fileChange = (_, list) => (addForm.files = list)
const fileRemove = (_, list) => (addForm.files = list)

/* 确认新增 */
const handleAddConfirm = async () => {
  const valid = await addFormRef.value.validate().catch(() => false)
  if (!valid) return

  uploading.value = true
  try {
    // 手动构造 FormData
    const fd = new FormData()
    Object.keys(addForm).forEach(k => {
      if (k !== 'files') fd.append(k, addForm[k])
    })
    addForm.files.forEach(f => fd.append('files', f.raw))

    const res = await addDataset(fd)

    if (res.code === 0) {
      ElMessage.success('新增数据集成功')
      addDialogVisible.value = false
      handleReset()          // 刷新列表
    } else {
      ElMessage.error(res.msg || '未知错误')
    }
  } catch (e) {
    ElMessage.error('网络异常：' + e.message)
  } finally {
    uploading.value = false
  }
}

/* 查看 */
const handleView = (row) => {
  router.push({ path: '/dVersion', query: { datasetId: row.id, datasetName: row.name } })
}

/* 删除 */
const handleDelete = (row) => {
  ElMessageBox.confirm(`确定销毁数据集 ${row.name}？`, '提示', { type: 'warning' })
    .then(async () => {
      await destroyDataset(row.id)
      ElMessage.success('已销毁')
      loadData()
    })
    .catch(() => {})
}

/* 标签颜色 */
const getStatusTagType = (s) => {
  switch (s) {
    case '已发布': return 'success'
    case '未发布': return 'info'
    case '已销毁': return 'danger'
    default: return 'warning'
  }
}

onMounted(() => loadData())
</script>

<style scoped>
.upload-area {
  width: 100%;
}
.el-upload__tip {
  margin-top: 4px;
  color: #999;
  font-size: 12px;
}

.dataset-page {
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

.query-form {
  display: flex;
  align-items: center;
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

.dataset-table {
  margin: 0;
  border-bottom: 1px solid #f0f0f0;
}

.operation-buttons {
  display: flex;
  margin-left: -10px;
}

.pagination-container {
  padding: 16px 20px;
  display: flex;
  justify-content: flex-end;
}

.delete-btn {
  color: #ff4d4f;
}
</style>
