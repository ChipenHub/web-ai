<template>
  <div class="add-processing">
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/processed' }">数据处理</el-breadcrumb-item>
          <el-breadcrumb-item>新增处理</el-breadcrumb-item>
        </el-breadcrumb>

       <div class="header-box">
          <span class="title">新增处理</span>
          <div style="margin-left: 12px; display: flex; gap: 8px;">
            <el-tag 
              v-for="(info, index) in dvInfos" 
              :key="index" 
              type="primary" 
              size="large"
            >
              {{ info.dv_name || `未命名数据集${index + 1}` }}
            </el-tag>
          </div>
        </div>

        <el-row :gutter="16">
          <!-- ① 左：脚本树 + 队列 -->
          <el-col :span="5">
            <el-card shadow="hover" class="left-card">
              <template #header>
                <div class="card-header">
                  <span>选择处理方法</span>
                  <el-button type="primary" link size="small" @click="clearQueue">清空队列</el-button>
                </div>
              </template>
              <el-tree
                :data="methodTree"
                :props="treeProps"
                node-key="id"
                highlight-current
                :expand-on-click-node="false"
                @node-click="handleTreeClick"
              />
              <div class="queue-box">
                <div class="queue-title">待执行队列</div>
                <div
                  v-for="(item, idx) in runQueue"
                  :key="item.uuid"
                  class="queue-item"
                  :class="{ active: item.id === selectedLeaf }"
                  @click="selectedLeaf = item.id"
                >
                  <span class="queue-label">{{ item.label }}</span>
                  <div class="queue-ops">
                    <el-icon class="op-icon" @click.stop="moveUp(idx)"><Top /></el-icon>
                    <el-icon class="op-icon" @click.stop="moveDown(idx)"><Bottom /></el-icon>
                    <el-icon class="op-icon remove" @click.stop="runQueue.splice(idx, 1)"><Close /></el-icon>
                  </div>
                </div>
                <el-empty v-if="!runQueue.length" :image-size="40" description="暂未选择方法" />
              </div>
            </el-card>
          </el-col>

          <!-- ② 中：Python 脚本（无脚本时隐藏） -->
          <el-col :span="12">
            <el-card shadow="hover" class="mid-card" v-if="showScript">
              <template #header>
                <div class="code-header">
                  <span>Python 脚本</span>
                  <el-button type="primary" link size="small" @click="copyCode">复制</el-button>
                </div>
              </template>

              <!-- 编辑器外壳 -->
              <div class="editor-shell">
                <pre v-prism class="line-numbers language-python"><code>{{ currentPy }}</code></pre>
              </div>
            </el-card>

            <el-card shadow="hover" class="mid-card" v-else>
              <template #header>Python 脚本</template>
              <el-empty description="请选择脚本" />
            </el-card>
          </el-col>

          <!-- ③ 右：流水线 YAML -->
          <el-col :span="7">
            <el-card shadow="hover" class="right-card">
              <template #header>配置文件（YAML）</template>
              <div class="yaml-box">
                <textarea
                  v-model="pipelineYaml"
                  class="yaml-textarea"
                  spellcheck="false"
                />
              </div>
              <div class="run-bar">
                <el-button
                  type="primary"
                  size="medium"
                  :loading="running"
                  :disabled="runQueue.length === 0"
                  @click="handleRun"
                >
                  运行队列
                </el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </el-card>
    </el-main>

    <!-- 运行前版本信息弹窗 -->
    <el-dialog
      v-model="runBeforeDialogVisible"
      title="填写处理版本信息"
      width="420px"
      :close-on-click-modal="false"
    >
      <el-form label-position="top" :model="runBeforeForm" :rules="runBeforeRules" ref="runBeforeFormRef">
        <el-form-item label="版本名称" prop="pv_name">
          <el-input v-model="runBeforeForm.pv_name" placeholder="如 数据清洗v1.0" />
        </el-form-item>
        <el-form-item label="版本描述" prop="pv_description">
          <el-input
            v-model="runBeforeForm.pv_description"
            type="textarea"
            :rows="3"
            placeholder="本次处理的说明（如：去除空值+标准化）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleCancelRunBefore">取消</el-button>
        <el-button type="primary" :loading="runBeforeLoading" @click="confirmRunBefore">确定运行</el-button>
      </template>
    </el-dialog>

    <!-- 结果抽屉 -->
    <el-drawer
      v-model="drawerVisible"
      title="运行结果"
      direction="rtl"
      size="420"
      :close-on-click-modal="false"
    >
      <div class="drawer-body" v-if="processResult">
        <!-- 1. 结构化数据（CSV/TSV表格） -->
        <template v-if="processResult.raw_data.file_type === 'structured'">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="原始数据（表格）">
              {{ processResult.raw_data.stats.rows }} 行 × {{ processResult.raw_data.stats.columns }} 列
            </el-descriptions-item>
            <el-descriptions-item label="清洗后数据（表格）">
              {{ processResult.cleaned_data.stats.rows }} 行 × {{ processResult.cleaned_data.stats.columns }} 列
            </el-descriptions-item>
            <el-descriptions-item label="输出文件数">{{ processResult.output_files }} 个</el-descriptions-item>
          </el-descriptions>
        </template>

        <!-- 2. 图像文件 -->
        <template v-else-if="processResult.raw_data.file_type === 'image'">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="原始图像">
              尺寸: {{ processResult.raw_data.stats.width }} × {{ processResult.raw_data.stats.height }}px<br>
              色彩模式: {{ processResult.raw_data.stats.mode }}<br>
              大小: {{ processResult.raw_data.stats.size_kb }} KB
            </el-descriptions-item>
            <el-descriptions-item label="处理后图像">
              尺寸: {{ processResult.cleaned_data.stats.width }} × {{ processResult.cleaned_data.stats.height }}px<br>
              色彩模式: {{ processResult.cleaned_data.stats.mode }}<br>
              大小: {{ processResult.cleaned_data.stats.size_kb }} KB
            </el-descriptions-item>
            <el-descriptions-item label="预览">
              <!-- 图像预览（限制大小） -->
              <img 
                :src="getImageUrl()" 
                style="max-width: 300px; max-height: 200px; object-fit: contain;"
                alt="处理后图像"
              >
            </el-descriptions-item>
          </el-descriptions>
        </template>

        <!-- 3. 非结构化文本 -->
        <template v-else-if="processResult.raw_data.file_type === 'unstructured_text'">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="原始文本">
              有效行数: {{ processResult.raw_data.stats.line_count }}<br>
              字符数: {{ processResult.raw_data.stats.char_count }}<br>
              单词数: {{ processResult.raw_data.stats.word_count }}
            </el-descriptions-item>
            <el-descriptions-item label="处理后文本">
              有效行数: {{ processResult.cleaned_data.stats.line_count }}<br>
              字符数: {{ processResult.cleaned_data.stats.char_count }}<br>
              单词数: {{ processResult.cleaned_data.stats.word_count }}
            </el-descriptions-item>
          </el-descriptions>
        </template>

        <!-- 4. 未知类型（通用展示） -->
        <template v-else>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="原始文件">
              类型: {{ processResult.raw_data.file_type }}<br>
              大小: {{ processResult.raw_data.stats.size_kb || 0 }} KB
            </el-descriptions-item>
            <el-descriptions-item label="处理后文件">
              类型: {{ processResult.cleaned_data.file_type }}<br>
              大小: {{ processResult.cleaned_data.stats.size_kb || 0 }} KB
            </el-descriptions-item>
            <el-descriptions-item label="输出文件数">{{ processResult.output_files }} 个</el-descriptions-item>
          </el-descriptions>
        </template>

        <div class="drawer-footer">
          <el-button @click="handleDownload">下载结果</el-button>
          <el-button type="success" @click="handleSaveToDataset">保存到数据集</el-button>
        </div>
      </div>
      <el-empty v-else description="结果加载中..." />
    </el-drawer>

    <!-- 保存弹窗 -->
    <el-dialog
      v-model="saveDialogVisible"
      title="保存到数据集版本记录"
      width="420px"
      :close-on-click-modal="false"
    >
      <el-form label-position="top">
        <el-form-item label="版本名称">
          <el-input v-model="saveForm.name" placeholder="如 v2.0.0" />
        </el-form-item>
        <el-form-item label="版本描述">
          <el-input
            v-model="saveForm.desc"
            type="textarea"
            :rows="3"
            placeholder="本次变更说明"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="saveDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saveLoading" @click="confirmSave">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, getCurrentInstance } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import yaml from 'js-yaml'
import { Top, Bottom, Close } from '@element-plus/icons-vue'
import TopNav from '@/components/train/TopNav.vue'
import { getProcessedById } from '@/api/processed'
import { runProcess } from '@/api/pv'
import { getMethodTree } from '@/api/method'
import { getVersionScriptContent } from '@/api/mv'

/* -------------------- 基础数据 -------------------- */
const route = useRoute()
const processedId = route.query.processedId
const dataSetName = ref('')
const dvInfos = ref([])          // [{d_id:xx,dv_name:xx}, ...]
const running = ref(false)
const saveLoading = ref(false)
const processResult = ref(null)
const drawerVisible = ref(false)
const saveDialogVisible = ref(false)

/* -------------------- 初始化 -------------------- */
onMounted(async () => {
  if (!processedId) return ElMessage.error('缺少 processedId')
  try {
    const processed = await getProcessedById(processedId)
    dvInfos.value = processed.dv_infos || []
    dataSetName.value = dvInfos.value[0]?.dv_name || '未命名数据集'
    methodTree.value = await getMethodTree()
  } catch (e) {
    ElMessage.error('初始化失败：' + e.message)
  }
})

/* -------------------- 方法树 -------------------- */
const methodTree = ref([])
const treeProps = { label: 'label', isLeaf: 'leaf' }

/* -------------------- 队列逻辑 -------------------- */
const runQueue = ref([])   // {uuid, id, label, mv_file_path, mv_params}
let uid = 0
function handleTreeClick(node) {
  if (!node.leaf) return
  runQueue.value.push({
    uuid: uid++,
    id: node.id,               // method_version.id
    label: node.label,
    mv_file_path: node.mvFilePath,   // <-- 后端需要的路径字段
    mv_params: node.mvParams
  })
  selectedLeaf.value = node.id
}
function clearQueue() { runQueue.value = []; selectedLeaf.value = null }
function moveUp(idx) {
  if (idx === 0) return; [runQueue.value[idx], runQueue.value[idx - 1]] = [runQueue.value[idx - 1], runQueue.value[idx]]
}
function moveDown(idx) {
  if (idx === runQueue.value.length - 1) return; [runQueue.value[idx], runQueue.value[idx + 1]] = [runQueue.value[idx + 1], runQueue.value[idx]]
}

/* -------------------- 脚本展示 -------------------- */
const selectedLeaf = ref(null)
const currentPy = ref('')
const showScript = computed(() => !!selectedLeaf.value)
watch(selectedLeaf, async id => {
  if (!id) return
  try {
    currentPy.value = (await getVersionScriptContent(id)).content
  } catch { currentPy.value = '# 脚本加载失败' }
})

/* -------------------- YAML 预览 -------------------- */
const pipelineYaml = computed(() => {
  if (!runQueue.value.length) return '# 请先选择处理方法'
  
  // 多输入场景：遍历 dvInfos 生成所有输入文件路径
  const inputFiles = dvInfos.value.map(info => ({
    file: `${info.dv_name}${info.file_suffix}`,
    dv_id: info.dv_id
  }))
  
  // 输出后缀取第一个数据集的后缀（或根据业务逻辑调整）
  const outputSuffix = dvInfos.value[0]?.file_suffix || '.csv'
  const outputFileName = `${dataSetName.value}_result${outputSuffix}`

  const steps = runQueue.value.map((it, idx) => ({
    step: idx + 1,
    script: it.label,
    params: it.mv_params || {}
  }))
  
  return yaml.dump({
    input: inputFiles, // 多输入：数组形式
    pipeline: steps,
    output: { file: outputFileName }
  }, { indent: 2 })
})

/* -------------------- 运行前弹窗 -------------------- */
const runBeforeDialogVisible = ref(false)
const runBeforeFormRef = ref()
const runBeforeLoading = ref(false)
const runBeforeForm = ref({ pv_name: '', pv_description: '' })
const runBeforeRules = ref({
  pv_name: [
    { required: true, message: '版本名称不能为空', trigger: 'blur' }
  ],
  pv_description: [
    { required: true, message: '版本描述不能为空', trigger: 'blur' }
  ]
})

function handleCancelRunBefore() {
  runBeforeForm.value = { pv_name: '', pv_description: '' }
  runBeforeDialogVisible.value = false
}

/* -------------------- 运行 / 结果 -------------------- */
function handleRun() {
  if (!runQueue.value.length) return ElMessage.warning('请先选择处理方法')
  runBeforeDialogVisible.value = true
}

async function confirmRunBefore() {
  if (!runBeforeFormRef.value) return
  const valid = await runBeforeFormRef.value.validate()
  if (!valid) return

  runBeforeLoading.value = true
  try {
    // 1. 数据集 id 列表
    const dIds = dvInfos.value.map(it => it.dv_id).filter(Boolean).join(',')
    // 2. 按顺序把脚本文件路径带上（后端可按此顺序读取）
    const mvInfo = runQueue.value.map(it => ({
      mv_id: it.id,
      mv_name: it.label,
      mv_file_path: it.mv_file_path
    }))

    const requestData = {
      p_id: processedId,
      dv_ids: dIds,                           // 字符串或数组都行，后端会 split
      mv_info: JSON.stringify(mvInfo),        // ① 数组→字符串
      pv_name: runBeforeForm.value.pv_name,
      pv_description: runBeforeForm.value.pv_description,
      pv_config_file: pipelineYaml.value,     // 直接传YAML原始字符串
      create_by: 1,
      create_name: '管理员'
    }

    const res = await runProcess(requestData)
    if (res.code === 200) {
      ElMessage.success('运行成功')
      processResult.value = res.pv_result
      drawerVisible.value = true
      runBeforeDialogVisible.value = false
      runBeforeForm.value = { pv_name: '', pv_description: '' }
    } else {
      ElMessage.error(res.msg || '运行失败')
    }
  } catch (e) {
    ElMessage.error('运行接口异常：' + e.message)
  } finally {
    runBeforeLoading.value = false
  }
}

/* -------------------- 下载 / 保存 -------------------- */
function handleDownload() {
  const blob = new Blob([pipelineYaml.value], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${dataSetName.value}_pipeline.yaml`
  a.click()
  URL.revokeObjectURL(url)
  ElMessage.success('开始下载')
}

function handleSaveToDataset() {
  saveDialogVisible.value = true
}

function confirmSave() {
  saveLoading.value = true
  // 实际项目中这里应该调用保存API
  setTimeout(() => {
    saveLoading.value = false
    saveDialogVisible.value = false
    drawerVisible.value = false
    ElMessage.success('已保存到数据集')
  }, 800)
}

function copyCode() {
  navigator.clipboard.writeText(currentPy.value)
  ElMessage.success('已复制')
}

function getImageUrl() {
  // 实际项目中应该从后端获取图片URL
  return 'https://picsum.photos/300/200'
}
</script>

<style scoped>
/* ---------- 整体 ---------- */
.add-processing {
  background: #f5f7fa;
  min-height: 100vh;
}
.main-container {
  padding: 20px;
}
.main-card {
  border-radius: 8px;
  overflow: hidden;
}
.breadcrumb {
  padding: 10px 20px;
  border-bottom: 1px solid #f0f0f0;
}
.header-box {
  padding: 12px 20px;
  display: flex;
  align-items: center;
}
.title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}
.left-card,
.mid-card,
.right-card {
  height: 600px;
  display: flex;
  flex-direction: column;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* ---------- 队列 ---------- */
.queue-box {
  margin-top: 16px;
  flex: 1;
  overflow-y: auto;
}
.queue-title {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}
.queue-item {
  display: flex;
  align-items: center;
  background: #f7f8fa;
  border-radius: 4px;
  padding: 6px 8px;
  margin-bottom: 6px;
  font-size: 13px;
  cursor: pointer;
}
.queue-item.active {
  background: #e6f7ff;
  border: 1px solid #91d5ff;
}
.queue-label {
  flex: 1;
}
.queue-ops {
  display: flex;
  gap: 6px;
}
.op-icon {
  cursor: pointer;
  color: #666;
  font-size: 14px;
}
.op-icon:hover {
  color: #409eff;
}
.op-icon.remove:hover {
  color: #f56c6c;
}

/* 卡片 body 撑满 */
.mid-card :deep(.el-card__body) {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
/* 编辑器外壳 */
.editor-shell {
  flex: 1;
  overflow: auto;
  border-radius: 0 0 6px 6px;
  background: #1e1e1e;          /* VS Code 暗色背景 */
}
/* Prism 代码块 */
pre.line-numbers {
  margin: 0;
  padding: 12px;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 13px;
  line-height: 1.5;
}
/* 顶部小工具栏 */
.code-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* ---------- YAML ---------- */
.yaml-box {
  flex: 1;
  overflow: hidden;
}
.yaml-textarea {
  width: 95%;
  height: 100%;
  min-height: 460px; /* ≈ 14行 */
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 14px;
  padding: 8px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  resize: vertical;
  background: #fafafa;
}

/* ---------- 运行 ---------- */
.run-bar {
  display: flex;
  justify-content: flex-end;
}

/* ---------- 抽屉 ---------- */
.drawer-footer {
  margin-top: 24px;
  text-align: right;
}
</style>
