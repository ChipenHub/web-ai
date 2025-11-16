<template>
  <div class="version-list-page">
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/method' }">处理方法</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/method' }">方法管理</el-breadcrumb-item>
          <el-breadcrumb-item>版本列表</el-breadcrumb-item>
        </el-breadcrumb>

        <div slot="header" class="header-box">
          <span class="title">{{ methodName }}-版本列表</span>
        </div>

        <!-- 查询区域 -->
        <div class="query-container">
          <el-form :inline="true" :model="queryForm" size="medium" class="query-form">
            <el-form-item label="名称">
              <el-input
                v-model="queryForm.name"
                placeholder="请输入版本名称搜索"
                clearable
                style="width: 220px"
              />
            </el-form-item>

            <el-form-item label="状态">
              <el-select v-model="queryForm.status" clearable placeholder="全部" style="width: 120px">
                <el-option label="全部" value="" />
                <el-option label="已发布" value="已发布" />
                <el-option label="未发布" value="未发布" />
                <!-- <el-option label="已销毁" value="已销毁" /> -->
              </el-select>
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="handleQuery">查询</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <div class="action-bar">
          <div class="action-buttons" style="text-align: right">
            <el-button type="primary" size="medium" @click="handleAddVersion">
              <el-icon><Plus /></el-icon> 新增
            </el-button>
          </div>
        </div>

        <el-table :data="versionList" stripe style="width: 100%">
          <el-table-column type="selection" width="50" />
          <el-table-column prop="mv_number" label="版本号" width="100" />
          <el-table-column prop="mv_name" label="版本名称" width="200" />
          <el-table-column prop="mv_description" label="版本描述" show-overflow-tooltip />
          <el-table-column prop="mv_status" label="状态" width="120">
            <template #default="{ row }">
              <el-tag :type="getStatusTagType(row.mv_status)">
                {{ row.mv_status }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="create_by" label="创建人" width="120" />
          <el-table-column prop="create_time" label="创建时间" width="200" />
          <el-table-column label="操作" width="200">
            <template #default="{ row }">
              <div class="operation-buttons">
                <el-button type="text" size="small" @click="handleView(row)">查看</el-button>
                <el-button
                  v-if="row.mv_status === '未发布'"
                  type="text"
                  size="small"
                  @click="handlePublish(row)"
                >
                  发布
                </el-button>
                <el-button
                  v-if="row.mv_status === '已发布'"
                  type="text"
                  size="small"
                  @click="handleUnpublish(row)"
                >
                  取消发布
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <div class="pagination-container">
          <el-pagination
            v-model:current-page="pagination.current"
            v-model:page-size="pagination.pageSize"
            :total="pagination.total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next, jumper"
            background
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </el-card>
    </el-main>

    <!-- 查看弹窗 -->
    <el-dialog v-model="viewVisible" title="版本详情" width="1000px" :close-on-click-modal="false">
      <div v-if="detail" class="view-content">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="版本号">{{ detail.mv_number }}</el-descriptions-item>
          <el-descriptions-item label="版本名称">{{ detail.mv_name }}</el-descriptions-item>
          <el-descriptions-item label="版本描述">{{ detail.mv_description || '-' }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(detail.mv_status)">
              {{ detail.mv_status }}
            </el-tag>
          </el-descriptions-item>

          <!-- 继承自 -->
          <el-descriptions-item v-if="detail.mv_info" label="继承自">
            <el-tag type="primary">
              {{ JSON.parse(detail.mv_info).mvName || '-' }}
            </el-tag>
          </el-descriptions-item>

          <el-descriptions-item label="创建人">{{ detail.create_name }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ detail.create_time }}</el-descriptions-item>

          <!-- 脚本参数 -->
          <el-descriptions-item label="脚本参数">
            <pre class="py">{{ JSON.stringify(JSON.parse(detail.mv_params || '{}'), null, 2) }}</pre>
          </el-descriptions-item>

          <!-- 脚本文件 -->
          <el-descriptions-item label="脚本文件">
            <pre class="py"><code class="language-python">{{ detail.scriptContent }}</code></pre>
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <template #footer>
        <el-button type="primary" @click="downloadScriptFile">下载脚本文件</el-button>
      </template>
    </el-dialog>

    <!-- 新增版本弹窗 -->
    <el-dialog
      v-model="addDialogVisible"
      title="新增版本"
      width="640px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="addFormRef"
        :model="addForm"
        :rules="addRules"
        label-width="110px"
        style="margin: 0 auto; width: 90%"
      >
        <el-form-item label="版本名称" prop="version_name">
          <el-input v-model="addForm.version_name" />
        </el-form-item>
        <el-form-item label="版本描述" prop="version_desc">
          <el-input v-model="addForm.version_desc" type="textarea" :rows="3" />
        </el-form-item>

        <!-- 选择基于已有版本 -->
        <el-form-item label="基于已有版本">
          <el-select
            v-model="selectedBaseVersionId"
            placeholder="请选择已有版本进行迭代"
            clearable
            style="width: 100%"
            :disabled="uploadFile"
            @change="handleBaseVersionChange"
            @clear="handleClearBase">
            <el-option
              v-for="v in allVersions"
              :key="v.id"
              :label="`${v.mv_number} - ${v.mv_name}`"
              :value="v.id"/>
          </el-select>
        </el-form-item>

        <!-- 上传文件 -->
        <el-form-item label="上传脚本">
          <el-upload
            action=""
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleFileChange"
            accept=".py"
          >
            <el-button size="small" type="primary">
              选择文件
            </el-button>
          </el-upload>
        </el-form-item>

        <!-- 脚本编辑区 -->
        <el-form-item label="清洗脚本">
          <template #label>
            <div class="label-with-tooltip">
              清洗脚本
              <el-tooltip 
                effect="dark" 
                placement="top"
                :content="scriptTips"
              >
                <el-icon><InfoFilled /></el-icon>
              </el-tooltip>
            </div>
          </template>
          <el-input
            v-model="addForm.scriptContent"
            type="textarea"
            :rows="12"
            :disabled="uploadFile"
            placeholder="请先选择已有版本或上传脚本文件"
          />
        </el-form-item>

        <!-- 脚本参数 -->
        <el-form-item label="脚本参数">
          <div style="width: 100%">
            <div
              v-for="(param, idx) in scriptParams"
              :key="idx"
              style="display: flex; gap: 8px; margin-bottom: 8px"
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
        <el-button @click="addDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleAddConfirm">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRoute, useRouter } from 'vue-router'
import { InfoFilled, Plus } from '@element-plus/icons-vue'
import TopNav from '@/components/train/TopNav.vue'
import dayjs from 'dayjs'
import Prism from 'prismjs'
import {
  getVersionPage,
  togglePublish,
  getVersionDetail,
  downloadScript,
  createVersion,
  getAllVersions,
  getVersionScriptContent
} from '@/api/mv'

const route = useRoute()
const router = useRouter()
const scriptTips = '脚本中必须包含input和output变量定义，这两个变量无需在参数列表中添加';
/* 查询 & 分页 */
const queryForm = reactive({ name: '', status: '' })
const pagination = reactive({ current: 1, pageSize: 10, total: 0 })
const versionList = ref([])

const methodId = ref('')
const methodName = ref('')

const allVersions = ref([])          // 下拉框数据源

/* 新增表单与弹窗 */
const addDialogVisible = ref(false)
const addForm = reactive({
  version_name: '',
  version_desc: '',
  scriptContent: ''
})
const addRules = {
  version_name: [{ required: true, message: '请输入版本名称', trigger: 'blur' }],
  version_desc: [{ required: true, message: '请输入版本描述', trigger: 'blur' }]
}
const addFormRef = ref()
const selectedBaseVersionId = ref(null)
const scriptParams = ref([])
const uploadFile = ref(false)
const baseScriptContent = ref('')   // 缓存基线脚本

const handleAddVersion = async () => {
  /* 重置表单 */
  selectedBaseVersionId.value = null
  baseScriptContent.value = ''
  uploadFile.value = false
  addForm.version_name = ''
  addForm.version_desc = ''
  addForm.scriptContent = ''
  scriptParams.value = []

  /* 拉取当前方法下的全部版本 */
  allVersions.value = await getAllVersions(methodId.value)
  addDialogVisible.value = true
}

const loadTable = async () => {
  const params = {
    methodId: methodId.value,
    name: queryForm.name,
    status: queryForm.status,
    current: pagination.current,
    pageSize: pagination.pageSize
  }
  const res = await getVersionPage(params)
  versionList.value = res.records
  pagination.total = res.total
}

const getStatusTagType = (s) => {
  switch (s) {
    case '已发布': return 'success'
    case '未发布': return 'info'
    case '已销毁': return 'danger'
    default: return 'warning'
  }
}

onMounted(() => {
  methodId.value = route.query.methodId
  methodName.value = route.query.methodName || '数据集'
  if (!methodId.value) {
    ElMessage.error('缺少方法ID')
    router.push('/method')
    return
  }
  loadTable()
})

/* 1. 用户选择/清空已有版本 */
const handleBaseVersionChange = async () => {
  if (!selectedBaseVersionId.value) return;          // 组件自动 null 不处理
  try {
    const { content, mv_params = {} } = await getVersionScriptContent(selectedBaseVersionId.value);
    addForm.scriptContent = content;
    baseScriptContent.value = content;
    scriptParams.value = Object.entries(mv_params).map(([k, v]) => ({ key: k, value: String(v) }));
    uploadFile.value = false;                        // 标记为“模式=下拉框”
  } catch (e) {
    ElMessage.error('拉取脚本失败：' + (e.msg || e.message));
  }
};

/* 2. 用户点下拉框的“清空”图标 */
const handleClearBase = () => {
  addForm.scriptContent = '';
  scriptParams.value = [];
  baseScriptContent.value = '';
  uploadFile.value = false;
};

/* 3. 上传文件（完全独立）*/
const handleFileChange = ({ raw }) => {
  if (!raw) return;
  const reader = new FileReader();
  reader.onload = () => {
    addForm.scriptContent = reader.result;
    scriptParams.value = [];           // ★ 清空参数
    uploadFile.value = true;           // 标记为“模式=上传”
    selectedBaseVersionId.value = null; // 仅把下拉框设空，不再触发 watch
  };
  reader.readAsText(raw);
};

const addParam = () => {
  scriptParams.value.push({ key: '', value: '' });
};

const removeParam = idx => {
  scriptParams.value.splice(idx, 1);
};

/* 保存前置比对 */
const handleAddConfirm = async () => {
  await addFormRef.value.validate()
  if (!addForm.scriptContent.trim()) {
    ElMessage.warning('请填写脚本内容')
    return
  }
  /* 与基线版本内容比对 */
  if (selectedBaseVersionId.value) {
    if (addForm.scriptContent === baseScriptContent.value) {
      ElMessage.warning('脚本内容与选择版本完全一致，无法保存')
      return
    }
  }
  const paramsObj = {}
  scriptParams.value.forEach(p => {
    if (p.key.trim()) paramsObj[p.key.trim()] = p.value.trim()
  })
  const data = {
    methodId: Number(methodId.value),
    versionName: addForm.version_name,
    versionDesc: addForm.version_desc,
    scriptContent: addForm.scriptContent,
    scriptParams: paramsObj,
    mvInfo: selectedBaseVersionId.value
    ? { mvId: selectedBaseVersionId.value, mvName: allVersions.value.find(v => v.id === selectedBaseVersionId.value)?.mv_name || '' }
    : {},
    createBy: 1,
    createName: '当前用户'
  }
  const res = await createVersion(data)
  if (res.ok) {
    ElMessage.success('新增成功')
    addDialogVisible.value = false
    loadTable()
  } else {
    ElMessage.error('保存失败')
  }
}

/* 发布 / 取消发布 */
const handlePublish = async (row) => {
  await ElMessageBox.confirm('确认发布该版本？', '提示', { type: 'warning' })
  const res = await togglePublish({ id: row.id, publish: true })
  if (res.ok) {
    ElMessage.success('发布成功')
    loadTable()
  }
}
const handleUnpublish = async (row) => {
  await ElMessageBox.confirm('确认取消发布？', '提示', { type: 'warning' })
  const res = await togglePublish({ id: row.id, publish: false })
  if (res.ok) {
    ElMessage.success('取消发布成功')
    loadTable()
  }
}

/* 查看 & 下载 */
const viewVisible = ref(false)
const detail = ref(null)
const handleView = async (row) => {
  detail.value = await getVersionDetail(row.id)
  viewVisible.value = true
  nextTick(() => Prism.highlightAll())
}
const downloadScriptFile = async () => {
  const blob = await downloadScript(detail.value.mv_file_path)
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${detail.value.mv_name}.py`
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('开始下载脚本文件')
}

/* 查询 & 分页 */
const handleQuery = () => {
  pagination.current = 1
  loadTable()
}
const handleReset = () => {
  queryForm.name = ''
  queryForm.status = ''
  handleQuery()
}
const handleSizeChange = (v) => {
  pagination.pageSize = v
  loadTable()
}
const handleCurrentChange = (v) => {
  pagination.current = v
  loadTable()
}
</script>


<style scoped>
.version-list-page {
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
  gap: 16px;
  flex-wrap: wrap;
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
.pagination-container {
  padding: 16px 20px;
  display: flex;
  justify-content: flex-end;
}
.operation-buttons {
  display: flex;
  gap: 8px;
  margin-left: -10px;
}
.view-content {
  padding: 10px 0;
}
.view-item {
  display: flex;
  margin-top: 12px;
  align-items: flex-start;
}
.view-label {
  width: 100px;
  font-weight: 500;
  color: #666;
}
.view-value {
  flex: 1;
  color: #333;
  white-space: pre-wrap;
}
.py {
  background: #2d2d2d;
  color: #f8f8f2;
  padding: 12px;
  border-radius: 4px;
  font-family: Consolas, Monaco, monospace;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 400px;
  overflow-y: auto;
}
</style>