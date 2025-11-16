<template>
  <div class="ds-method-page">
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/method' }">处理方法</el-breadcrumb-item>
          <el-breadcrumb-item>方法管理</el-breadcrumb-item>
        </el-breadcrumb>

        <div slot="header" class="header-box"><span class="title">方法管理</span></div>

        <!-- 查询 -->
        <div class="query-container">
          <el-form :inline="true" :model="queryForm" size="medium">
            <el-form-item label="方法名称">
              <el-input v-model="queryForm.name" placeholder="请输入名称搜索" clearable style="width: 220px" @keyup.enter="handleQuery"/>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleQuery">查询</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 操作区 -->
        <div class="action-bar">
          <el-button type="primary" size="medium" @click="handleAdd">+ 新增方法</el-button>
        </div>

        <!-- 表格 -->
        <el-table :data="tableData" stripe style="width: 100%; margin-top: 16px" class="dataset-table">
          <el-table-column type="selection" width="50" :selectable="canSelect"/>
          <el-table-column prop="m_name" label="方法名称" width="180"/>
          <el-table-column prop="m_description" label="方法描述" show-overflow-tooltip/>
          <el-table-column prop="owner_type" label="所属" width="100"/>
          <el-table-column prop="create_name" label="创建人" width="120"/>
          <el-table-column prop="create_time" label="创建时间" width="200"/>
          <el-table-column label="操作" width="200" align="left">
            <template #default="{ row }">
              <div class="operation-buttons">
                <el-button type="text" size="small" @click="handleView(row)">查看</el-button>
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
            layout="total, sizes, prev, pager, next, jumper"
            background
            @size-change="loadData"
            @current-change="loadData"
          />
        </div>

        <!-- 新增弹窗：带版本信息 -->
        <el-dialog v-model="dialogVisible" title="新增处理方法" width="600px" @close="resetForm">
          <el-form ref="formRef" :model="form" label-width="110px" :rules="formRules" style="width: 90%; margin: 0 auto">
            <el-form-item label="方法名称" prop="m_name"><el-input v-model="form.m_name" placeholder="请输入名称"/></el-form-item>
            <el-form-item label="方法描述" prop="m_description"><el-input v-model="form.m_description" type="textarea" :rows="3" placeholder="请输入描述"/></el-form-item>
            <el-form-item label="版本名称" prop="mv_name"><el-input v-model="form.mv_name" placeholder="如 V1.0"/></el-form-item>
            <el-form-item label="版本描述" prop="mv_description"><el-input v-model="form.mv_description" type="textarea" :rows="2" placeholder="版本描述"/></el-form-item>
            <el-form-item label="所属" prop="owner_type">
              <el-radio-group v-model="form.owner_type"><el-radio label="个人">个人</el-radio><el-radio label="团队">团队</el-radio></el-radio-group>
            </el-form-item>
            <el-form-item v-if="form.owner_type==='团队'" label="选择团队" prop="owner_id">
              <el-select v-model="form.owner_id" placeholder="请选择团队"><el-option v-for="t in teamOptions" :key="t.id" :label="t.name" :value="t.id"/></el-select>
            </el-form-item>
            <el-form-item label="上传脚本" prop="file">
              <el-upload ref="uploadRef" accept=".py" :limit="1" :auto-upload="false" :on-change="handleFileChange" :on-remove="handleFileRemove">
                <el-button type="primary">选择文件</el-button>
                <template #tip><div class="el-upload__tip">仅支持 .py 文件</div></template>
              </el-upload>
            </el-form-item>
            <!-- 脚本参数 -->
            <el-form-item label="脚本参数">
              <div style="width:100%;">
                <div
                  v-for="(param,idx) in scriptParams"
                  :key="idx"
                  style="display:flex;gap:8px;margin-bottom:8px;"
                >
                  <el-input v-model="param.key" placeholder="参数名" />
                  <el-input v-model="param.value" placeholder="默认值" />
                  <el-button size="small" @click="removeParam(idx)">删除</el-button>
                </div>
                <el-button size="small" @click="addParam">+ 添加参数</el-button>
              </div>
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="dialogVisible = false">取消</el-button>
            <el-button type="primary" @click="handleConfirm">确认</el-button>
          </template>
        </el-dialog>

      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import TopNav from '@/components/train/TopNav.vue'
import {
  getMethodPage,
  addMethod
} from '@/api/method'

const route = useRoute()
const router = useRouter()

/* ---------- 查询 / 分页 ---------- */
const queryForm = reactive({ name: '' })
const pagination = reactive({ current: 1, pageSize: 10, total: 0 })
const tableData = ref([])

const loadData = async () => {
  const res = await getMethodPage({
    current: pagination.current,
    size: pagination.pageSize,
    name: queryForm.name.trim() || undefined
  })
  tableData.value = res.data.records
  pagination.total = res.data.total
}
onMounted(loadData)

const handleQuery = () => { pagination.current = 1; loadData() }
const handleReset = () => { queryForm.name = ''; handleQuery() }

/* ---------- 新增 ---------- */
const dialogVisible = ref(false)
const dialogEdit    = ref(false)
const formRef = ref(null)
const uploadRef = ref(null)
const form = reactive({
  m_name: '',
  m_description: '',
  mv_name: '',
  mv_description: '',
  owner_type: '个人',
  owner_id: 1,
  file: null
})
const formRules = {
  m_name: [{ required: true, message: '请输入方法名称' }],
  m_description: [{ required: true, message: '请输入方法描述' }],
  mv_name: [{ required: true, message: '请输入版本名称' }],
  mv_description: [{ required: true, message: '请输入版本描述' }],
  owner_type: [{ required: true }],
  owner_id: [{ required: true, message: '请选择团队' }]
}
const teamOptions = ref([])   // 团队列表由后端返回

const handleAdd = () => {
  resetForm()
  dialogVisible.value = true
}
const handleFileChange = (uploadFile) => {
  if (!uploadFile.name.endsWith('.py')) {
    ElMessage.error('仅支持 .py 文件')
    uploadRef.value.clearFiles()
    return
  }
  form.file = uploadFile.raw
}
const handleFileRemove = () => (form.file = null)


// 参数数组
const scriptParams = ref([])

const addParam = () => scriptParams.value.push({ key: '', value: '' })
const removeParam = (idx) => scriptParams.value.splice(idx, 1)

// 组装成 json 传给后端
const buildParamsJson = () => {
  const obj = {}
  scriptParams.value.forEach(({ key, value }) => {
    if (key.trim()) obj[key.trim()] = value.trim()
  })
  return JSON.stringify(obj)
}

// 确认提交
const handleConfirm = () => {
  formRef.value.validate(async valid => {
    if (!valid) return
    if (form.owner_type === '团队' && !form.owner_id) return ElMessage.warning('请选择团队')
    if (!form.file) return ElMessage.warning('请上传脚本')

    const fd = new FormData()
    fd.append('m_name', form.m_name)
    fd.append('m_description', form.m_description)
    fd.append('mv_name', form.mv_name)
    fd.append('mv_description', form.mv_description)
    fd.append('owner_type', form.owner_type)
    fd.append('owner_id', form.owner_id)
    fd.append('file', form.file)
    fd.append('mv_params', buildParamsJson())   // <-- 新增

    const res = await addMethod(fd)
    ElMessage.success('新增成功')
    dialogVisible.value = false
    loadData()
  })
}

// 重置参数
const resetForm = () => {
  formRef.value?.resetFields()
  uploadRef.value?.clearFiles()
  scriptParams.value = []   // 清空参数
  Object.assign(form, {
    m_name: '',
    m_description: '',
    mv_name: '',
    mv_description: '',
    owner_type: '个人',
    owner_id: 1,
    file: null
  })
}

/* ---------- 查看 ---------- */
const handleView = (row) => {
  router.push({ path: '/mVersion', query: { methodId: row.id, methodName: row.m_name } })
}
</script>

<style scoped>
.ds-method-page {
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
.dataset-table {
  margin: 0;
  border-bottom: 1px solid #f0f0f0;
}
.pagination-container {
  padding: 16px 20px;
  display: flex;
  justify-content: flex-end;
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
.operation-buttons {
  display: flex;
  margin-left: -10px;
}
.query-container {
  padding: 16px 20px;
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
}
.action-bar {
  padding: 16px 20px;
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: flex-end;
}
</style>