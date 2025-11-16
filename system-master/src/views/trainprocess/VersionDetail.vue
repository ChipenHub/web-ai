<template>
  <div class="version-detail-page">
    <TopNav />

    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/experiments' }">实验</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ name: 'ExperimentVersions', params: { experimentName } }">
            版本列表
          </el-breadcrumb-item>
          <el-breadcrumb-item v-if="!showRunScript">版本详情</el-breadcrumb-item>
          <el-breadcrumb-item v-if="showRunScript">新建版本</el-breadcrumb-item>
        </el-breadcrumb>

        <div class="header-box flex-between">
          <span v-if="showRunScript" class="title">新建实验版本</span>
          <span v-else class="title">实验版本详情</span>
          <div class="actions">
            <span class="version-badge">当前版本：{{ versionId || '未选择' }}</span>
          </div>
        </div>

        <div class="config-tabs">
          <div class="tab" :class="{ active: activeTab === 'pipeline' }" @click="activeTab='pipeline'">流水线配置</div>
          <div class="tab" :class="{ active: activeTab === 'param' }" @click="activeTab='param'">参数配置</div>
          <!-- <div class="tab" :class="{ active: activeTab === 'metric' }" @click="activeTab='metric'">指标配置</div> -->
          <div class="tab" :class="{ active: activeTab === 'algo' }" @click="activeTab='algo'">算法选项</div>
          <div class="tab" :class="{ active: activeTab === 'dataset' }" @click="activeTab='dataset'">数据集选项</div>
          <div class="tab" :class="{ active: activeTab === 'model' }" @click="activeTab='model'">模型选项</div>
        </div>

        <div v-if="['pipeline','param','metric'].includes(activeTab)" class="panel-toolbar">
          <el-select v-model="selectedFormat" placeholder="文件格式" size="small" style="width: 140px">
            <el-option label="YAML" value="yaml" />
            <el-option label="JSON" value="json" />
            <el-option label="TOML" value="toml" />
            <el-option label="Python" value="py" />
          </el-select>
          <el-button v-if="showRunScript" type="primary" size="small" @click="runScript">运行脚本</el-button>
        </div>

        <!-- editors -->
        <div v-show="activeTab==='pipeline'" class="editor-wrapper">
          <QuillEditor v-model:content="pipelineContent" content-type="text" theme="snow" class="editor"/>
        </div>
        <div v-show="activeTab==='param'" class="editor-wrapper">
          <QuillEditor v-model:content="paramContent" content-type="text" theme="snow" class="editor"/>
        </div>
        <div v-show="activeTab==='metric'" class="editor-wrapper">
          <QuillEditor v-model:content="metricContent" content-type="text" theme="snow" class="editor"/>
        </div>

        <!-- 算法 Tab -->
        <div v-if="activeTab==='algo'" class="info-wrapper">
          <h3 v-if="showManageRow">选择算法</h3>
          <h3 v-else>算法信息</h3>
          <div class="input-row" v-if="showManageRow">
            <span>算法名称：</span>
            <el-select v-model="selectedAlgo" placeholder="选择算法" style="width: 200px">
              <el-option v-for="algo in algoOptions" :key="algo.name" :label="algo.name" :value="algo.name"/>
            </el-select>
            <span>算法版本：</span>
            <el-select v-model="selectedAlgoVersion" placeholder="选择算法版本" style="width: 200px">
              <el-option v-for="version in algoVersionOptions" :key="version.version_id" :label="version.version_name" :value="version.version_id"/>
            </el-select>
            <el-button type="primary" @click="addAlgo">添加算法</el-button>
          </div>

          <div v-for="(algo, index) in algoList" :key="'algo-'+index" class="meta-row">
            <el-tag type="info">算法名称：{{ algo.name }}</el-tag>
            <el-tag type="info">版本号：{{ algo.version_id }}</el-tag>
            <el-tag type="info">版本名称：{{ algo.version_name }}</el-tag>
            <el-tag type="info">描述：{{ algo.version_description }}</el-tag>
            <el-tag type="info">创建时间：{{ algo.created_at }}</el-tag>
            <el-tag type="info">标签：{{ algo.tags }}</el-tag>
            <el-button v-if="showManageRow" type="danger" size="small" @click="removeAlgo(index)">删除</el-button>
          </div>

          <div v-for="(algo, index) in algoList" :key="'algo-editor-'+index" class="editor-wrapper mt-2">
            <QuillEditor v-model:content="algo.editorContent" content-type="text" theme="snow" class="editor"/>
          </div>
        </div>

        <!-- 数据 Tab -->
        <div v-if="activeTab==='dataset'" class="info-wrapper">
          <h3 v-if="showManageRow">选择数据</h3>
          <h3 v-else>数据信息</h3>
          <div class="input-row" v-if="showManageRow">
            <span>数据集名称：</span>
            <el-select v-model="selectedData" placeholder="选择数据集" style="width: 200px">
              <el-option v-for="data in dataOptions" :key="data.name" :label="data.name" :value="data.name"/>
            </el-select>
            <span>数据版本：</span>
            <el-select v-model="selectedDataVersion" placeholder="选择数据版本" style="width: 200px">
              <el-option v-for="version in dataVersionOptions" :key="version.version_id" :label="version.version_name" :value="version.version_id"/>
            </el-select>
            <el-button type="primary" @click="addData">添加数据</el-button>
          </div>

          <div v-for="(data, index) in dataList" :key="'data-'+index" class="meta-row">
            <el-tag type="success">数据名称：{{ data.name }}</el-tag>
            <el-tag type="success">数据版本号：{{ data.version_id }}</el-tag>
            <el-tag type="success">数据版本名称：{{ data.version_name }}</el-tag>
            <el-tag type="success">描述：{{ data.version_description }}</el-tag>
            <el-tag type="success">创建时间：{{ data.created_at }}</el-tag>
            <el-tag type="success">状态：{{ data.status }}</el-tag>
            <el-button v-if="showManageRow" type="danger" size="small" @click="removeData(index)">删除</el-button>
          </div>
        </div>

        <!-- 模型 Tab -->
        <div v-if="activeTab==='model'" class="info-wrapper">
          <h3 v-if="showManageRow">选择模型</h3>
          <h3 v-else>数据信息</h3>
          <div class="input-row" v-if="showManageRow">
            <el-select v-model="selectedParentModel" placeholder="选择父模型" style="width: 220px">
              <el-option v-for="model in parentModelOptions" :key="model.name" :label="model.name" :value="model.name" />
            </el-select>
            <el-select v-model="selectedParentModelVersion" placeholder="选择父模型版本" style="width: 220px">
              <el-option v-for="ver in parentModelVersionOptions" :key="ver.version_id" :label="ver.version_name" :value="ver.version_id" />
            </el-select>
            <el-button type="primary" @click="addModel">添加模型</el-button>
          </div>

          <div v-for="(model, index) in modelList" :key="index" class="model-pair">
            <div class="model-col">
              <!-- 左列：父模型选择与详情（保持你的原逻辑） -->
              <div class="model-row">
                <h4 v-if="showManageRow">选择实验使用父模型</h4>
                <div class="meta-row">
                  <el-tag type="warning">模型名称：{{ model.parent.name }}</el-tag>
                  <el-tag type="warning">版本号：{{ model.parent.version_id }}</el-tag>
                  <el-tag type="warning">版本名称：{{ model.parent.version_name }}</el-tag>
                  <el-tag type="warning">状态：{{ model.parent.status }}</el-tag>
                  <el-tag type="warning">描述：{{ model.parent.version_description }}</el-tag>
                  <el-button v-if="showManageRow" type="danger" size="small" @click="removeAlgo(index)">删除</el-button>
                </div>

                <div class="file-box">
                  <h4>指标文件</h4>
                  <pre class="file-content">{{ model.parent.modelMetricFile }}</pre>
                  <h4>环境文件</h4>
                  <pre class="file-content">{{ model.parent.modelEnvFile }}</pre>
                </div>

                <div class="action-row mt-3" v-if="!showManageRow">
                  <!-- <el-button type="primary" @click="registerModel">注册模型</el-button> -->
                  <el-button @click="downloadModel">获取模型文件</el-button>
                </div>
              </div>

              <!-- 右列：子模型设置（必须保留） -->
              <div class="model-row" v-if="showManageRow">
                <h4>{{ editingIndex >= 0 ? '编辑子模型' : '新模型信息' }}</h4>
                <div class="input-row">
                  <el-input v-model="model.child.version_name" placeholder="新模型版本名称" style="width: 220px" />
                  <el-input v-model="model.child.version_id" placeholder="新模型版本号" style="width: 220px" />
                  <el-input v-model="model.child.version_description" placeholder="新模型版本描述" style="width: 220px" />
                  <el-input v-model="model.parent.version_name" :placeholder="selectedParentModel || '继承父模型'" style="width: 220px" disabled />
                </div>
              </div>
            </div>
          </div>
        </div>

      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import api from '../../api'
import TopNav from '../../components/train/TopNav.vue'
import { QuillEditor } from '@vueup/vue-quill'
import '@vueup/vue-quill/dist/vue-quill.snow.css'

const route = useRoute()

const experimentName = route.params.experimentName
const versionId = route.params.versionId

const activeTab = ref('pipeline')
const selectedFormat = ref('yaml')

// ====== 算法/数据（多条）=====
const algoOptions = ref([])
const algoVersionOptions = ref([])
const selectedAlgo = ref('')
const selectedAlgoVersion = ref('')
const algoList = ref([
  {
    name: 'algo-001',
    version_id: '1.0',
    version_name: 'v1.0',
    version_description: '示例算法一',
    created_at: '2025-09-01',
    tags: '分类',
    editorContent: ''
  },
  {
    name: 'algo-002',
    version_id: '2.0',
    version_name: 'v2.0',
    version_description: '示例算法二',
    created_at: '2025-09-02',
    tags: '回归',
    editorContent: ''
  }
])

const dataOptions = ref([])
const dataVersionOptions = ref([])
const selectedData = ref('')
const selectedDataVersion = ref('')
const dataList = ref([
  {
    name: 'dataset-001',
    version_id: '1.0',
    version_name: 'v1.0',
    version_description: '示例数据一',
    created_at: '2025-09-01',
    status: '已发布'
  },
  {
    name: 'dataset-002',
    version_id: '2.0',
    version_name: 'v2.0',
    version_description: '示例数据二',
    created_at: '2025-09-02',
    status: '草稿'
  }
])

// ====== 模型=====
const parentModelOptions = ref([])
const parentModelVersionOptions = ref([])
const selectedParentModel = ref('')
const selectedParentModelVersion = ref('')
const modelList = ref([
  {
    parent: {
      name: 'parent-model-001',
      version_id: '1.0',
      version_name: 'v1.0',
      version_description: '父模型示例一',
      status: '已发布',
      modelMetricFile: 'accuracy: 0.90\nloss: 0.1',
      modelEnvFile: 'python: 3.9\ntorch: 2.0'
    },
    child: {
      version_id: '',
      version_name: '',
      version_description: '',
      status: '未注册'
    }
  },
  {
    parent: {
      name: 'parent-model-002',
      version_id: '2.0',
      version_name: 'v2.0',
      version_description: '父模型示例二',
      status: '未注册',
      modelMetricFile: 'accuracy: 0.85\nloss: 0.2',
      modelEnvFile: 'python: 3.8\ntensorflow: 2.12'
    },
    child: {
      version_id: '',
      version_name: '',
      version_description: '',
      status: '未注册'
    }
  },
  {
    parent: {
      name: 'parent-model-002',
      version_id: '2.0',
      version_name: 'v2.0',
      version_description: '父模型示例二',
      status: '未注册',
      modelMetricFile: 'accuracy: 0.85\nloss: 0.2',
      modelEnvFile: 'python: 3.8\ntensorflow: 2.12'
    },
    child: {
      version_id: '',
      version_name: '',
      version_description: '',
      status: '未注册'
    }
  },
])
// 控制显示
const pageSource = route.query.source || ''
const showManageRow = ref(pageSource !== 'readonly')
const showRunScript = ref(pageSource !== 'readonly')
// 文件内容
const pipelineContent = ref('stages:\n  - train\n  - evaluate')
const paramContent = ref('learning_rate: 0.01\nbatch_size: 32')
const metricContent = ref('accuracy: 0.90\nloss: 0.1')

onMounted(async () => {
  await initVersionDetail()
})

// === 初始化 ===
async function initVersionDetail () {
  try {
    // const { data } = await api.get(`/versions/${versionId}`)
    const data = {
      pipeline_file: fakePipelineFile,
      param_file: fakeParamFile,
      metric_file: fakeMetricFile,
      // 假设后端现在也可以返回多条；这里仍兼容单条
      algos: [ { id: fakeAlgoMeta.name, version_id: fakeAlgoMeta.version_id } ],
      datasets: [ { id: fakeDataMeta.name, version_id: fakeDataMeta.version_id } ],
      modelList: [ // 父模型列表（继承自父版本）
       {
          parent: { name: fakeModelMeta.name, version_id: fakeModelMeta.version_id, version_name: fakeModelMeta.version_name },
          child: { name: fakeModelMeta.name, version_id: fakeModelMeta.version_id, version_name: fakeModelMeta.version_name },
        }
      ]
    }

    // 配置文件
    pipelineContent.value = data.pipeline_file
    paramContent.value = data.param_file
    metricContent.value = data.metric_file

    // 算法（初始化为多条）
    algoOptions.value = [{ ...fakeAlgoMeta }]
    algoVersionOptions.value = [{ version_id: '1.0', version_name: 'v1.0' }]

    ;(data.algos || []).forEach(a => {
      const meta = { ...fakeAlgoMeta, name: a.id, version_id: a.version_id, editorContent: '' }
      if (!algoList.value.find(x => x.name === meta.name && x.version_id === meta.version_id)) {
        algoList.value.push(meta)
      }
    })

    // 数据（初始化为多条）
    dataOptions.value = [{ ...fakeDataMeta }]
    dataVersionOptions.value = [{ version_id: '1.0', version_name: 'v1.0' }]

    ;(data.datasets || []).forEach(d => {
      const meta = { ...fakeDataMeta, name: d.id, version_id: d.version_id }
      if (!dataList.value.find(x => x.name === meta.name && x.version_id === meta.version_id)) {
        dataList.value.push(meta)
      }
    })

  } catch (err) {
    console.error('初始化失败', err)
  }
}

// ===== 算法方法 =====
function addAlgo () {
  if (!selectedAlgo.value || !selectedAlgoVersion.value) return
  const verMeta = algoVersionOptions.value.find(v => v.version_id === selectedAlgoVersion.value)
  const item = {
    ...fakeAlgoMeta,
    name: selectedAlgo.value,
    version_id: selectedAlgoVersion.value,
    version_name: verMeta?.version_name || selectedAlgoVersion.value,
    editorContent: ''
  }
  if (!algoList.value.find(a => a.name === item.name && a.version_id === item.version_id)) {
    algoList.value.push(item)
  }
}
function removeAlgo (index) {
  algoList.value.splice(index, 1)
}

// ===== 数据方法 =====
function addData () {
  if (!selectedData.value || !selectedDataVersion.value) return
  const verMeta = dataVersionOptions.value.find(v => v.version_id === selectedDataVersion.value)
  const item = {
    ...fakeDataMeta,
    name: selectedData.value,
    version_id: selectedDataVersion.value,
    version_name: verMeta?.version_name || selectedDataVersion.value
  }
  if (!dataList.value.find(d => d.name === item.name && d.version_id === item.version_id)) {
    dataList.value.push(item)
  }
}
function removeData (index) {
  dataList.value.splice(index, 1)
}

// ===== 模型方法 =====
async function addModel () {
  // 这里用假数据模拟根据 selectedParentModel / Version 拉取详情
  if (!selectedParentModel.value) return
  const verMeta = parentModelVersionOptions.value.find(v => v.version_id === selectedParentModelVersion.value)
  modelMeta.value = {
    ...fakeModelMeta,
    name: selectedParentModel.value,
    version_id: selectedParentModelVersion.value || fakeModelMeta.version_id,
    version_name: verMeta?.version_name || fakeModelMeta.version_name
  }
}


// ===== 其他保持原有入口 =====
function runScript () {
  console.log('运行脚本 with format:', selectedFormat.value)
  console.log('pipeline:', pipelineContent.value)
  console.log('param:', paramContent.value)
  console.log('metric:', metricContent.value)
}
function registerModel () {
  console.log('注册模型（示例 stub）')
}
function downloadModel () {
  console.log('下载模型文件（示例 stub）')
}

// 当选择父模型改变时，右侧“继承父模型”联动
watch(selectedParentModel, (val) => {
  inheritedParentModel.value = val
})
</script>

<style scoped>
.version-detail-page {
  background-color: #f5f7fa;
  min-height: 100vh;
}
.main-container { padding: 20px; }
.main-card { max-width: 1200px; margin: 0 auto; border-radius: 8px; }
.breadcrumb { padding: 10px 20px; border-bottom: 1px solid #f0f0f0; }
.header-box { padding: 16px 20px; border-bottom: 1px solid #f0f0f0; display: flex; justify-content: space-between; align-items: center; }
.title { font-size: 18px; font-weight: 600; color: #333; }
.actions { display: flex; align-items: center; gap: 8px; }
.version-badge { background: #2563eb; color: #fff; font-size: 13px; padding: 4px 10px; border-radius: 12px; }
.config-tabs { display: flex; gap: 8px; padding: 10px 20px; border-bottom: 1px solid #f0f0f0; background: #fff; }
.tab { padding: 8px 12px; border-radius: 6px; cursor: pointer; font-size: 14px; background: #fff; border: 1px solid #dcdfe6; }
.tab.active { background: #ecf5ff; border-color: #409eff; color: #409eff; font-weight: 600; }
.panel-toolbar { display: flex; align-items: center; gap: 12px; padding: 12px 20px; background: #fff; border-bottom: 1px solid #f0f0f0; }
.editor-wrapper { min-height: 360px; padding: 12px 20px; background: #fbfdff; border-bottom: 1px solid #f0f0f0; }
.editor { height: 100%; min-height: 360px; border: 1px solid #dcdfe6; border-radius: 6px; }
.info-wrapper { padding: 20px; background: #fff; }
.input-row { display: flex; gap: 12px; flex-wrap: wrap; }
.meta-list { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.meta-row { display: flex; gap: 8px; background: #f0f8ff; padding: 8px; border-radius: 6px; margin-bottom: 12px; flex-wrap: wrap; }
.file-box { margin-top: 12px; }
.file-box h4 { margin: 8px 0; font-size: 15px; font-weight: 600; color: #333; }
.file-content { background: #1e1e1e; color: #dcdcdc; font-family: 'Fira Code', Consolas, monospace; font-size: 13px; line-height: 1.6; padding: 12px; border-radius: 6px; border: 1px solid #444; overflow-x: auto; white-space: pre; max-height: 300px; }
.model-columns {
  display: flex;
  gap: 24px;
  margin-top: 16px;
}
.model-col { flex: 1; background: #fafafa; padding: 16px; border-radius: 8px; border: 1px solid #ebeef5; }
.model-col h4 { margin-bottom: 12px; font-size: 15px; font-weight: 600; color: #333; }

/* 模型配对列表 */
.pair-list { display: flex; flex-direction: column; gap: 12px; margin-bottom: 8px; }
.pair-row { background: #fafafa; border: 1px solid #ebeef5; border-radius: 8px; padding: 12px; }
.pair-left, .pair-right { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.pair-right { margin-top: 6px; }
.model-pair {
  display: flex;
  gap: 24px;
  margin-top: 16px;
}
</style>
