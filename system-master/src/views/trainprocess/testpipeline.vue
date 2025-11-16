<template>
  <div class="version-detail-page">
    <TopNav />

    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <!-- 面包屑 -->
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/experiments' }">实验</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ name: 'ExperimentVersions', params: { experimentId } }">版本列表</el-breadcrumb-item>
          <el-breadcrumb-item v-if="!showRunScript">版本详情</el-breadcrumb-item>
          <el-breadcrumb-item v-if="showRunScript">新建版本</el-breadcrumb-item>
        </el-breadcrumb>

        <div
          class="header-box"
          :class="showRunScript ? 'add-mode' : 'detail-mode'"
        >
          <span v-if="showRunScript" class="title">新建实验版本</span>
          <span v-else class="title">实验版本详情</span>
          <div class="actions">
            <span v-if="!showManageRow" class="version-badge">当前版本：{{ currentVersion || '未选择' }}</span>
            <span v-if="showManageRow" class="version-badge">继承自父版本：{{ parentVersion || '未选择' }}</span>
          </div>
        </div>

        <!-- 三栏布局 -->
        <div class="three-col-layout">
          <!-- 左列：阶段列表 -->
          <div class="left-col">
            <div class="left-header">
              <h4>阶段列表</h4>
              <el-button type="primary" size="mini" @click="addStage" v-if="showManageRow">新增阶段</el-button>
            </div>

            <!-- scrollbar 容器 - 简洁单行 el-menu 列表 -->
            <el-scrollbar class="stage-scroll" style="height: calc(100vh - 240px);">
              <el-menu class="stage-menu" :default-active="String(activeStageIndex)" >
                <el-menu-item
                  v-for="(s, idx) in stages"
                  :key="idx"
                  :index="String(idx)"
                  @click="activeStageIndex = idx"
                  :title="( (s.algo?.algo_name || s.algoBrief?.name) || '未选算法') + ' @ ' + (s.algo?.version_number || s.algoBrief?.version_number || '-') + ' — ' + ((s.datasets?.length) || (s.datasetIds?.length) || (s.datasetBrief?.length) || 0) + ' 数据 / ' + ((s.inputModels?.length) || (s.inputModelIds?.length) || 0) + '/' + ((s.outputModels?.length) || (s.outputModelIds?.length) || 0) + ' 模型'"
                >
                  <!-- 单行显示：阶段 + 算法@版本（左） | 数据/模型 数量（右） -->
                  <div class="stage-row">
                    <div class="stage-left">
                      <span class="stage-label">阶段 {{ idx + 1 }}</span>
                      <span class="stage-algo" v-if="s.algo"> — {{ s.algo.algo_name }}@{{ s.algo.version_number }}</span>
                      <span class="stage-algo" v-else-if="s.algoBrief"> — {{ s.algoBrief.name }}@{{ s.algoBrief.version_number }}</span>
                      <span class="stage-algo" v-else> — 未选算法</span>
                    </div>
                    <div class="stage-right">
                      <span>{{ (s.datasets?.length) || (s.datasetIds?.length) || (s.datasetBrief?.length) || 0 }} 数据</span>
                      <span class="sep">|</span>
                      <span>{{ (s.inputModels?.length) || (s.inputModelIds?.length) || 0 }} / {{ (s.outputModels?.length) || (s.outputModelIds?.length) || 0 }} 模型</span>
                    </div>
                  </div>
                </el-menu-item>
              </el-menu>
            </el-scrollbar>

            <div class="left-footer" v-if="stages.length">
              <el-button type="danger" size="mini" @click="removeStage(activeStageIndex)" v-if="showManageRow">删除当前阶段</el-button>
            </div>
          </div>

          <!-- 中列：阶段详情-->
          <div class="middle-col">
            <div class="middle-header">
              <h4>阶段详情 - 第 {{ activeStageIndex + 1 }} 阶段</h4>
              <div class="stage-actions">
                <el-tag v-if="activeStageForShow?.algo" type="info">{{ activeStageForShow.algo.algo_name }}@{{ activeStageForShow.algo.version_number }}</el-tag>
                <el-tag v-if="activeStageForShow?.datasets?.length" type="success">{{ activeStageForShow.datasets.length }} 数据</el-tag>
                <el-tag v-if="activeStageForShow?.inputModels?.length" type="warning">{{ activeStageForShow.inputModels.length }} 基础模型</el-tag>
                <el-tag v-if="activeStageForShow?.outputModels?.length" type="warning">{{ activeStageForShow.outputModels.length }} 生成模型</el-tag>
              </div>
            </div>

            <div v-if="activeStageForShow" class="stage-detail">
              <el-collapse v-model="stageCollapse">
                <!-- 算法区域 -->
                <el-collapse-item title="算法" :name="'algo'">
                  <!-- 基本信息 -->
                  <el-descriptions column="1" size="small" border>
                    <el-descriptions-item label="算法名称">{{ activeStageForShow.algo?.algo_name || activeStageForShow.algoBrief?.name || '-' }}</el-descriptions-item>
                    <el-descriptions-item label="版本号">{{ activeStageForShow.algo?.version_number || activeStageForShow.algoBrief?.version_number || '-' }}</el-descriptions-item>
                    <el-descriptions-item label="描述">{{ activeStageForShow.algo?.version_description || '-' }}</el-descriptions-item>
                    <el-descriptions-item label="创建人">{{ activeStageForShow.algo?.create_name || '-' }}</el-descriptions-item>
                  </el-descriptions>

                  <!-- 脚本内容用 collapse 控制 -->
                  <el-collapse v-model="algoScriptCollapse" class="script-box">
                    <el-collapse-item title="算法内容" name="script">
                      <CodeBlock
                        v-if="activeStageForShow.algo?.version_script"
                        :code="activeStageForShow.algo.version_script"
                        language="python"
                      />
                      <div v-else class="empty-note">未关联脚本</div>
                    </el-collapse-item>
                  </el-collapse>
                </el-collapse-item>

                <!-- 多数据集展示 -->
                <el-collapse-item title="数据集" :name="'datasets'">
                  <div>
                    <div v-if="activeStageForShow.datasets && activeStageForShow.datasets.length">
                      <el-collapse>
                        <el-collapse-item
                          v-for="(ds, i) in activeStageForShow.datasets"
                          :key="ds.id || i"
                          :title="`${ds.dataset_name || ds.base_name || ds.name || '数据'} @ ${ds.dv_number || ds.version_name || ds.version_number || '-'}`"
                        >
                          <el-descriptions column="1" size="small" border>
                            <el-descriptions-item label="数据名称">{{ ds.dataset_name || ds.base_name || ds.name || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="版本号">{{ ds.dv_number || ds.version_name || ds.version_number || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="描述">{{ ds.dv_description || ds.version_description || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="创建时间">{{ ds.create_at || ds.create_time || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="创建人">{{ ds.create_name || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="文件路径">{{ ds.dv_file_path || '-' }}</el-descriptions-item>
                          </el-descriptions>
                          <div style="margin-top:8px">
                            <el-button type="danger" size="mini" @click="removeDatasetFromStage(i)" v-if="showManageRow">删除该数据</el-button>
                          </div>
                        </el-collapse-item>
                      </el-collapse>
                    </div>
                    <div v-else class="empty-note">当前阶段尚未添加数据</div>
                  </div>
                </el-collapse-item>

                <!-- 输入模型 -->
                <el-collapse-item title="基础模型" :name="'input-models'">
                  <div>
                    <div v-if="activeStageForShow.inputModels && activeStageForShow.inputModels.length">
                      <el-collapse>
                        <el-collapse-item
                          v-for="(m, i) in activeStageForShow.inputModels"
                          :key="m.id || i"
                          :title="`${m.inputModel_name || m.Model_name || m.name || '模型'} @ ${m.version_number || '-'}`"
                        >
                          <el-descriptions column="1" size="small" border>
                            <el-descriptions-item label="模型名称">{{ m.inputModel_name || m.Model_name || m.name || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="版本号">{{ m.version_number || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="描述">{{ m.version_description || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="创建时间">{{ m.create_at || m.create_time || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="指标">{{ m.metrics || '-' }}</el-descriptions-item>
                          </el-descriptions>
                          <div style="margin-top:8px">
                            <el-button type="danger" size="mini" @click="removeInputModelFromStage(i)" v-if="showManageRow">删除该基础模型</el-button>
                            <el-button type="primary" size="mini" @click="downloadModelFile(m)">下载模型文件</el-button>
                          </div>
                        </el-collapse-item>
                      </el-collapse>
                    </div>
                    <div v-else class="empty-note">当前阶段尚未添加基础模型</div>
                  </div>
                </el-collapse-item>

                <!-- 生成模型 -->
                <el-collapse-item title="生成模型" :name="'output-models'">
                  <div>
                    <div v-if="activeStageForShow.outputModels && activeStageForShow.outputModels.length">
                      <el-collapse>
                        <el-collapse-item
                          v-for="(m, i) in activeStageForShow.outputModels"
                          :key="m.id || i"
                          :title="`${m.outputModel_name || m.Model_name || m.name || '生成模型'} @ ${m.version_number || '-'}`"
                        >
                          <el-descriptions column="1" size="small" border>
                            <el-descriptions-item label="模型名称">{{ m.outputModel_name || m.Model_name || m.name || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="版本号">{{ m.version_number || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="描述">{{ m.version_description || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="创建时间">{{ m.create_at || '-' }}</el-descriptions-item>
                            <el-descriptions-item label="指标">{{ m.metrics || '-' }}</el-descriptions-item>
                          </el-descriptions>
                          <div style="margin-top:8px">
                            <el-button type="danger" size="mini" @click="removeOutputModelFromStage(i)" v-if="showManageRow">删除该生成模型</el-button>
                          </div>
                        </el-collapse-item>
                      </el-collapse>
                    </div>
                    <div v-else class="empty-note">当前阶段尚未添加生成模型</div>
                  </div>
                </el-collapse-item>

                <!-- 配置文件：与算法绑定 -->
                <el-collapse-item title="配置文件" :name="'config'">
                  <template v-if="showManageRow">
                    <!-- 编辑模式：使用配置编辑控件 -->
                    <PytorchConfigScript 
                      :initialConfig="activeStageForShow.algo?.configContent"
                      @applyScript="handleApplyScript"
                    />
                  </template>
                  <template v-else>
                    <!-- 只读模式：展示后端返回的配置文件和脚本 -->
                    <div v-if="activeStageForShow.algo?.configContent">
                      <h5>配置文件</h5>
                      <CodeBlock 
                        :code="activeStageForShow.algo.configContent"
                        language="yaml"
                      />
                    </div>

                    <div v-if="activeStageForShow.algo?.tainScript" style="margin-top:10px">
                      <h5>生成脚本</h5>
                      <CodeBlock 
                        :code="activeStageForShow.algo.tainScript"
                        language="python"
                      />
                    </div>

                    <div v-if="!activeStageForShow.algo?.configContent && !activeStageForShow.algo?.tainScript" class="empty-note">
                      未提供配置文件或脚本
                    </div>
                  </template>


                </el-collapse-item>

              </el-collapse>
            </div>

            <div v-else class="empty-note">没有选中阶段</div>
          </div>

          <!-- 右列：操作区（添加算法/数据/模型/脚本/配置） -->
          <div class="right-col" v-if="showManageRow">
            <div class="right-header">
              <h4>编辑 / 添加 (当前阶段)</h4>
            </div>
            <el-card class="op-card" shadow="never">
              <el-collapse accordion>
                <!-- 添加算法 -->
                <el-collapse-item title="添加 / 替换算法" name="algo">
                  <h5>选择新算法</h5>
                  <div class="op-row">
                    <el-select v-model="selectedAlgo" placeholder="选择算法" style="width: 100%">
                      <el-option v-for="a in algoOptions" :key="a.id" :label="a.a_name || a.name || a[1]" :value="a.id || a[0]"/>
                    </el-select>
                  </div>
                  <div class="op-row" style="margin-top:8px;">
                    <el-select v-model="selectedAlgoVersion" placeholder="选择算法版本" style="width: 100%">
                      <el-option v-for="v in algoVersionOptions" :key="v.id" :label="v.version_name || v[1]" :value="v.id || v[0]"/>
                    </el-select>
                  </div>
                  <div style="margin-top:10px">
                    <el-button type="primary" @click="addAlgo" :disabled="!showManageRow">添加新的算法到当前阶段</el-button>
                  </div>
                  <h5>选择已有算法</h5>
                  <div class="op-row" style="margin-top:8px;">
                    <el-select v-model="selectedAlgoFromUsed" placeholder="选择已有算法" style="width: 100%">
                      <el-option
                        v-for="a in algorithmsList"
                        :key="a.id"
                        :label="a.algo_name || a.name"
                        :value="a.id"
                      />
                    </el-select>
                  </div>
                  <div style="margin-top:10px">
                    <el-button type="success" @click="addAlgoFromUsed" :disabled="!showManageRow">添加已有算法到当前阶段</el-button>
                  </div>
                </el-collapse-item>

                <!-- 添加数据 -->
                <el-collapse-item title="添加数据集" name="dataset">
                  <h5>选择新数据</h5>
                  <div class="op-row">
                    <el-select v-model="selectedData" placeholder="选择数据集" style="width: 100%">
                      <el-option v-for="d in dataOptions" :key="d.id" :label="d.d_name || d.name" :value="d.id"/>
                    </el-select>
                  </div>
                  <div class="op-row" style="margin-top:8px;">
                    <el-select v-model="selectedDataVersion" placeholder="选择数据版本" style="width: 100%">
                      <el-option v-for="dv in dataVersionOptions" :key="dv.id" :label="dv.version_name || dv.dv_number" :value="dv.id"/>
                    </el-select>
                  </div>
                  <div style="margin-top:10px">
                    <el-button type="primary" @click="addData" :disabled="!showManageRow">添加新的数据到当前阶段</el-button>
                  </div>
                  <h5>选择已有数据</h5>
                  <div class="op-row" style="margin-top:8px;">
                    <el-select v-model="selectedDataFromUsed" placeholder="选择已有数据" style="width: 100%">
                      <el-option
                        v-for="d in datasetsList"
                        :key="d.id"
                        :label="d.dataset_name || d.name"
                        :value="d.id"
                      />
                    </el-select>
                  </div>
                  <div style="margin-top:10px">
                    <el-button type="success" @click="addDataFromUsed" :disabled="!showManageRow">添加已有数据到当前阶段</el-button>
                  </div>
                </el-collapse-item>

                <!-- 添加基础模型 -->
                <el-collapse-item title="添加基础模型" name="input-model">
                  <!-- 方式一：选择外部模型 -->
                  <h5>方式一：选择外部模型</h5>
                  <div class="op-row">
                    <el-select v-model="selectedInputModel" placeholder="选择模型" style="width: 100%">
                      <el-option v-for="m in inputModelOptions" :key="m.id" :label="m.m_name || m.name" :value="m.id"/>
                    </el-select>
                  </div>
                  <div class="op-row" style="margin-top:8px;">
                    <el-select v-model="selectedInputModelVersion" placeholder="选择模型版本" style="width: 100%">
                      <el-option v-for="mv in inputModelVersionOptions" :key="mv.id" :label="mv.version_name" :value="mv.id"/>
                    </el-select>
                  </div>
                  <div style="margin-top:10px;">
                    <el-button type="primary" @click="addInputModel" :disabled="!showManageRow">
                      使用外部模型
                    </el-button>
                  </div>

                  <h5>方式二：选择已有模型</h5>
                  <div class="op-row" style="margin-top:20px;">
                    <el-select v-model="selectedInputModelFromUsed" placeholder="选择已有模型" style="width: 100%">
                      <el-option
                        v-for="m in modelsList"
                        :key="m.id"
                        :label="m.inputModel_name || m.outputModel_name || m.name"
                        :value="m.id"
                      />
                    </el-select>
                  </div>
                  <div style="margin-top:10px;">
                    <el-button type="success" @click="addInputModelFromUsed" :disabled="!showManageRow">
                      使用已有模型
                    </el-button>
                  </div>
                </el-collapse-item>

                <!-- 右列：添加中间模型 -->
                <el-collapse-item title="添加中间模型" name="mid-model">
                  <el-input v-model="newMidModel.outputModel_name" placeholder="模型名称" size="small" />
                  <el-input v-model="newMidModel.version_description" placeholder="描述" size="small" style="margin-top:8px" />
                  <div style="margin-top:10px">
                    <el-button type="primary" @click="addMidModel" :disabled="!showManageRow">添加中间模型</el-button>
                  </div>
                </el-collapse-item>

                <!-- 添加生成模型 -->
                <el-collapse-item title="添加生成模型" name="output-model">
                  <el-input v-model="newModel.outputModel_name" placeholder="模型名称/所属" size="small" />
                  <el-input v-model="newModel.version_name" placeholder="版本名称" size="small" style="margin-top:8px" />
                  <el-input v-model="newModel.version_description" placeholder="版本描述" size="small" style="margin-top:8px" />
                  <div style="margin-top:10px">
                    <el-button type="primary" @click="addOutputModel" :disabled="!showManageRow">添加生成模型</el-button>
                  </div>
                </el-collapse-item>

                <!-- 运行实验 -->
                <div style="margin-top: 8px;">
                  <el-button type="primary" @click="runExperiment" :disabled="!showManageRow">运行实验</el-button>
                </div>
              </el-collapse>

            </el-card>
          </div>
        </div>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { useRoute } from 'vue-router'
import api from '../../api'
import TopNav from '../../components/train/TopNav.vue'
import '@vueup/vue-quill/dist/vue-quill.snow.css'
import CodeBlock from './CodeBlock.vue'
import { algorithmAPI } from '../../api/algorithm'
import { getDatasetPage } from '@/api/dataset'
import { getVersionPage, getVersionDetail } from '@/api/dv'
import { modelAPI } from '../../api/model'
import { ElMessage } from 'element-plus'
import PytorchConfigScript from './pythonScipt.vue' // 你之前写的构建脚本函数


const route = useRoute()

const experimentId = route.params.experimentId
const versionId = route.params.versionId
const parentVersion = route.query.parentVersion
const currentVersion = route.query.currentVersion
const versionName = route.query.versionName
const experimentName = route.query.experimentName
const description = route.query.description
const ownerType = route.query.ownerType

// 控制显示
const pageSource = route.query.source || ''
const showManageRow = ref(pageSource !== 'readonly')
const showRunScript = ref(pageSource !== 'readonly')

// ------------------ 原有下拉/示例数据（保留） ------------------
const algoOptions = ref([])
const algoVersionOptions = ref([])
const selectedAlgo = ref('')
const selectedAlgoVersion = ref('')
const algo = ref({
  algo_id: 1,
  algo_name: 'algo-001',
  id: 4,
  version_number: 'v1.0',
  version_name: '名称v1.0',
  version_description: '示例算法一',
  create_at: '2025-09-01',
  create_name: "张三",
  version_status: '分类',
  version_script: 
`def train_step(model, data, target, criterion, optimizer):
    optimizer.zero_grad()
    output = model(data)
    loss = criterion(output, target)
    loss.backward()
    optimizer.step()
    return loss.item()
`,
  configContent: `data:
  dataset_path: "./data"
  normalize_mean: 0.1307
  normalize_std: 0.3081

model:
  model_path: "./model/mnist_cnn.pth"

hyperparams:
  batch_size: 64
  lr: 0.01
  epochs: 5
  log_interval: 100
  optimizer: "SGD"          # 支持 SGD, Adam 等
  loss_fn: "CrossEntropyLoss" # 支持 CrossEntropyLoss, MSELoss 等

metrics:
  - accuracy
  - loss
`,
  tainScript:`
  import torch
import torch.nn as nn
import torch.optim as optim

from torchvision import datasets, transforms
from torch.utils.data import random_split, DataLoader

transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.1307,), (0.3081,))
])
full_dataset = datasets.MNIST(root="./data", train=True, download=True, transform=transform)
train_size = int(0.8 * len(full_dataset))
test_size = len(full_dataset) - train_size
train_dataset, test_dataset = random_split(full_dataset, [train_size, test_size])
train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
test_loader = DataLoader(test_dataset, batch_size=64, shuffle=False)

raise ValueError("必须在配置文件中提供 model_path")

optimizer = optim.SGD(model.parameters(), lr=0.01)
criterion = nn.CrossEntropyLoss()

# 训练步骤方法
def train_step(data, target, model, criterion, optimizer):
    optimizer.zero_grad()
    output = model(data)
    loss = criterion(output, target)
    loss.backward()
    optimizer.step()
    return loss

# 训练循环
for epoch in range(5):
    model.train()
    for batch_idx, (data, target) in enumerate(train_loader):
        loss = train_step(data, target, model, criterion, optimizer)
        if batch_idx % 100 == 0:
            print(f"Epoch {epoch+1}/5, Step {batch_idx}, Loss: {loss.item():.4f}")


# 测试阶段
model.eval()
with torch.no_grad():
    test_loss = 0
    correct = 0
    total = 0
    for data, target in test_loader:
        output = model(data)
        loss = nn.CrossEntropyLoss()(output, target)
        test_loss += loss.item() * data.size(0)
        pred = output.argmax(dim=1)
        total += target.size(0)
        correct += (pred == target).sum().item()

accuracy = correct / total
print("Test Accuracy:", accuracy)
avg_loss = test_loss / total
print("Test Loss:", avg_loss)

# 保存模型
save_path = "trained_model.pth"
torch.save(model.state_dict(), save_path)
print(f"模型已保存到 {save_path}")
    
  `
})

const dataOptions = ref([])
const dataVersionOptions = ref([])
const selectedData = ref('')
const selectedDataVersion = ref('')
const dataset = ref({
  dataset_id: 1,
  dataset_name: 'dataset-001',
  id: 1,
  dv_number: 'v1.0',
  dv_name: '名称v1.0',
  dv_description: '示例数据一',
  create_at: '2025-09-01',
  create_name:"李四",
  dv_status: '已发布',
  dv_file_path: 'D:/pycharm/Mlmanger_backend/system/workspace/data.csv'
})

const inputModelOptions = ref([])
const inputModelVersionOptions = ref([])
const selectedInputModel = ref(null)
const selectedInputModelVersion = ref(null)
//作为添加的最终的输出模型
const newModel = ref({
  outputModel_name: '',
  version_name: '',
  version_description: '',
  status: '未发布'
})
//作为添加的不需要保存的中间模型
const newMidModel = ref({
  outputModel_name: '',
  version_description: ''
})
const Model = ref({
  Model_id: 1,
  Model_name: 'model-001',
  id: 6,
  version_number: 'v1.0',
  version_name: '名称v1.0',
  version_description: '父模型示例一',
  create_at: '2025-09-01',
  create_name:"李四",
  version_status: '已发布',
  metrics: 'accuracy: 0.90\nloss: 0.1',
  version_file_path: 'D:/pycharm/Mlmanger_backend/system/workspace/model.pkl'
})


// ------------------ 新增：资源列表（algorithms/datasets/models） ------------------
const algorithmsList = ref([]) 
const datasetsList = ref([])
const modelsList = ref([])
const selectedAlgoFromUsed = ref(null)
const selectedDataFromUsed = ref(null)
const selectedInputModelFromUsed = ref(null)

// ------------------ stages（只保存结构） ------------------
const stages = ref([])
const activeStageIndex = ref(0)
const stageCollapse = ref(['algo', 'config', 'datasets', 'input-models', 'output-models'])


// 原来的 activeStage 现在做成计算合并视图（用于 template 显示），不改变原始 stages 数据
const rawSelectedStage = computed(() => stages.value[activeStageIndex.value] || null)

const activeStageForShow = computed(() => {
  const selectedStage = rawSelectedStage.value
  if (!selectedStage) return null

  // ---------- algo ----------
  let algoObj = selectedStage.algo || null
  if (!algoObj && selectedStage.algoId) {
    algoObj = algorithmsList.value.find(a => a.id === selectedStage.algoId) || null
  }
  // fallback to algoBrief minimal shape
  if (!algoObj && selectedStage.algoBrief) {
    algoObj = {
      id: selectedStage.algoBrief.id,
      algo_name: selectedStage.algoBrief.name,
      version_number: selectedStage.algoBrief.version_number,
      version_name: selectedStage.algoBrief.version_name
    }
  }

  // ---------- datasets ----------
  let dsArray = []
  if (Array.isArray(selectedStage.datasets) && selectedStage.datasets.length) {
    dsArray = selectedStage.datasets
  } else if (Array.isArray(selectedStage.datasetIds) && selectedStage.datasetIds.length) {
    dsArray = selectedStage.datasetIds.map(id => datasetsList.value.find(d => d.id === id)).filter(Boolean)
  } else if (Array.isArray(selectedStage.datasetBrief) && selectedStage.datasetBrief.length) {
    // datasetBrief is an array of minimal infos -> convert to display-friendly object
    dsArray = selectedStage.datasetBrief.map(b => ({
      id: b.id,
      dataset_name: b.name,
      dv_number: b.version_number,
      dv_name: b.version_name,
      dv_description: b.description || ''
    }))
  }

  // ---------- input models ----------
  let inModels = []
  if (Array.isArray(selectedStage.inputModels) && selectedStage.inputModels.length) {
    inModels = selectedStage.inputModels
  } else if (Array.isArray(selectedStage.inputModelIds) && selectedStage.inputModelIds.length) {
    inModels = selectedStage.inputModelIds.map(id => modelsList.value.find(m => m.id === id)).filter(Boolean)
  } else if (Array.isArray(selectedStage.inputModelBrief) && selectedStage.inputModelBrief.length) {
    inModels = selectedStage.inputModelBrief.map(b => ({
      id: b.id,
      inputModel_name: b.name,
      version_number: b.version_number,
      version_name: b.version_name
    }))
  }

  // ---------- output models ----------
  let outModels = []
  if (Array.isArray(selectedStage.outputModels) && selectedStage.outputModels.length) {
    outModels = selectedStage.outputModels
  } else if (Array.isArray(selectedStage.outputModelIds) && selectedStage.outputModelIds.length) {
    outModels = selectedStage.outputModelIds.map(id => modelsList.value.find(m => m.id === id)).filter(Boolean)
  } else if (Array.isArray(selectedStage.outputModelBrief) && selectedStage.outputModelBrief.length) {
    outModels = selectedStage.outputModelBrief.map(b => ({
      id: b.id,
      outputModel_name: b.name,
      version_number: b.version_number,
      version_name: b.version_name
    }))
  }

  return {
    ...selectedStage,
    algo: algoObj,
    datasets: dsArray,
    inputModels: inModels,
    outputModels: outModels
  }
})

// ------------------ 工具函数：列表去重添加 ------------------
function pushUniqueById(listRef, item, idKey = 'id') {
  if (!item || item[idKey] === undefined) return
  const exists = listRef.value.find(x => x[idKey] === item[idKey])
  if (!exists) listRef.value.push(item)
}

// ------------------ 页面初始化（保持示例数据） ------------------
onMounted(async () => {
  await initVersionDetail()
  await loadDropdownOptions()
})

// 若没有 versionId，保留你的示例 stage（并把示例资源放到资源列表中）
async function initVersionDetail() {
  try {
    const res = await api.get(`/experiments/experiments/version/${versionId}`)
    const detail = res.data || {}
    const pipeline = detail.pipeline_json || detail.stages || detail.pipeline || null
    //流水线结构和数据集、算法、模型列表分开
    if (pipeline) {
      try {
        const parsed = (typeof pipeline === 'string') ? JSON.parse(pipeline) : pipeline
        if (!parsed || parsed.length === 0) throw new Error('empty')

        stages.value = parsed
        // 将后端传回的具体的数据集等信息存到列表中
        (detail.algorithms || []).forEach(algo => pushUniqueById(algorithmsList, algo))
        (detail.datasets || []).forEach(ds => pushUniqueById(datasetsList, ds))
        (detail.models || []).forEach(m => pushUniqueById(modelsList, m))
        return
      } catch (e) {
        console.warn('解析后端 pipeline 失败，使用兼容旧结构', e)
      }
    }
  } catch (err) {
    console.error('初始化版本详情失败:', err)
    ElMessage.error('版本详情初始化失败（使用示例数据）')
    // 以下是添加假数据的逻辑
    const sampleStage = {
      id: 'stage-1',
      algoId: algo.value.id,
      datasetIds: [ dataset.value.id ],
      inputModelIds: [ Model.value.id ],
      outputModelIds: [ Model.value.id ],
      algoBrief: {
        id: algo.value.id,
        name: algo.value.algo_name,
        version_number: algo.value.version_number,
        version_name: algo.value.version_name,
        script:"",
        config:""
      },
      datasetBrief: [{
        id: dataset.value.id,
        name: dataset.value.dataset_name,
        version_number: dataset.value.dv_number || dataset.value.version_number,
        version_name: dataset.value.dv_name || dataset.value.version_name
      }],
      inputModelBrief: [{
        id: Model.value.id,
        name: Model.value.Model_name || Model.value.inputModel_name || Model.value.name,
        version_number: Model.value.version_number,
        version_name: Model.value.version_name
      }],
      outputModelBrief: [{
        id: Model.value.id,
        name: Model.value.Model_name || Model.value.outputModel_name || Model.value.name,
        version_number: Model.value.version_number,
        version_name: Model.value.version_name
      }]
    }
    stages.value = [ sampleStage ]
    pushUniqueById(algorithmsList, algo.value)
    pushUniqueById(datasetsList, dataset.value)
    pushUniqueById(modelsList, Model.value)
  }
}

// ========== 加载下拉数据（保留现有行为） ==========
async function loadDropdownOptions() {
  try {
    const algo_res = await algorithmAPI.getAlgorithms()
    algoOptions.value = algo_res.data.data || []

    if (algoOptions.value.length > 0) {
      const firstAlgo = algoOptions.value[0]
      selectedAlgo.value = firstAlgo.id || firstAlgo[0] || ''
      await loadAlgoVersions(selectedAlgo.value)
    }

    // 数据集
    const params = { current: 1, pageSize: 9999 }
    try {
      const data_res = await getDatasetPage(params)
      dataOptions.value = (data_res.data.data && data_res.data.data.list) ? data_res.data.data.list : (data_res.data.data || [])
      if (dataOptions.value.length > 0) {
        selectedData.value = dataOptions.value[0].id
        await loadDataVersions(selectedData.value)
      }
    } catch (e) {
      console.warn('加载数据集列表失败（可忽略）', e)
      dataOptions.value = []
    }

    const modelRes = await modelAPI.getModels()
    inputModelOptions.value = modelRes.data.data || []
    if (inputModelOptions.value.length > 0) {
      selectedInputModel.value = inputModelOptions.value[0].id
      await loadModelVersions(selectedInputModel.value)
    }
  } catch (err) {
    console.error('下拉框数据加载失败:', err)
  }
}

async function loadAlgoVersions(algoId) {
  if (!algoId) return
  try {
    const res = await algorithmAPI.getAlgorithmVersions(algoId)
    algoVersionOptions.value = res.data.data || []
  } catch (err) {
    console.error('算法版本加载失败:', err)
  }
}

async function loadDataVersions(datasetId) {
  if (!datasetId) return
  try {
    const params = { datasetId, current: 1, pageSize: 9999 }
    const res = await getVersionPage(params)
    dataVersionOptions.value = (res.data.data && res.data.data.records) ? res.data.data.records : (res.data.data || [])
  } catch (err) {
    console.error('数据集版本加载失败:', err)
  }
}

async function loadModelVersions(modelId) {
  if (!modelId) return
  try {
    const res = await modelAPI.getModelVersions(modelId)
    inputModelVersionOptions.value = res.data.data || []
  } catch (err) {
    console.error('模型版本加载失败:', err)
  }
}

// 监控 selected 变化（保留）
watch(selectedAlgo, (newVal) => { if (newVal) loadAlgoVersions(newVal) })
watch(selectedData, (newVal) => { if (newVal) loadDataVersions(newVal) })
watch(selectedInputModel, (newVal) => { if (newVal) loadModelVersions(newVal) })
watch(selectedInputModel, (val) => {
  const model = inputModelOptions.value.find(m => m.id === val)
  newModel.value.outputModel_name = model ? (model.m_name || model.name) : ''
})

// addStage：创建 id 与 id数组（保持兼容）
// 我在这里初始化了各类 brief 数组，避免后续 push 时出错
function addStage() {
  const idx = stages.value.length + 1
  const newStage = {
    id: `stage-${idx}`,
    // topology (ids)
    algoId: null,
    datasetIds: [],
    inputModelIds: [],
    outputModelIds: [],
    algoBrief: null,
    datasetBrief: [],
    inputModelBrief: [],
    outputModelBrief: []
  }
  stages.value.push(newStage)
  activeStageIndex.value = stages.value.length - 1
}

function removeStage(index) {
  if (index < 0 || index >= stages.value.length) return
  stages.value.splice(index, 1)
  activeStageIndex.value = Math.max(0, Math.min(activeStageIndex.value, stages.value.length - 1))
  ElMessage.success('阶段已删除')
}

// 处理 applyScript 事件
// 处理 applyScript 事件：更新当前阶段的算法脚本和配置
function handleApplyScript({ script, config }) {
  const stage = stages.value[activeStageIndex.value]
  if (!stage) {
    ElMessage.warning('未选中阶段，无法应用脚本')
    return
  }

  // 更新脚本
  if (script) {
    if (!stages.value[activeStageIndex.value]) addStage()
    //向阶段中添加基本信息
    stages.value[activeStageIndex.value].algoBrief.script = script
  }

  // 更新配置
  if (config) {
    if (!stages.value[activeStageIndex.value]) addStage()
    //向阶段中添加基本信息
    stages.value[activeStageIndex.value].algoBrief.config = config
  }

  ElMessage.success('脚本和配置已应用到当前阶段')
}


// addAlgo: 获取算法版本详情，加入 algorithmsList，并把 stage.algoId 设置为版本 id
async function addAlgo () {
  if (!selectedAlgo.value || !selectedAlgoVersion.value) {
    ElMessage.warning('请选择算法与版本')
    return
  }
  try {
    const res = await algorithmAPI.getAlgorithmVersionById(selectedAlgo.value, selectedAlgoVersion.value)
    const detail = res.data.data || {}
    const algoOption = algoOptions.value.find(a => a.id === selectedAlgo.value) || {}
    const algoName = algoOption.a_name || algoOption.name || algoOption[1] || ''

    const algoObj = {
      algo_id: selectedAlgo.value,
      algo_name: algoName,
      id: detail.id,
      version_number: selectedAlgoVersion.value,
      version_name: detail.version_name,
      version_description: detail.version_description,
      create_at: detail.create_at || detail.create_time || '',
      create_name: detail.create_name || '',
      version_status: detail.version_status || '',
      version_script: detail.version_script || '',
      configContent: detail.config || ''
    }

    // 保存到全局算法列表（资源列表）
    pushUniqueById(algorithmsList, algoObj)
    //如果缺少阶段添加阶段
    if (!stages.value[activeStageIndex.value]) addStage()
    //向阶段中添加基本信息
    stages.value[activeStageIndex.value].algoId = algoObj.id
    stages.value[activeStageIndex.value].algoBrief =  {
      id: algoObj.id,
      name: algoObj.algo_name,
      version_number: algoObj.version_number,
      version_name: algoObj.version_name
    }
    ElMessage.success('算法已添加到当前阶段（资源列表已更新）')
  } catch (err) {
    console.error('获取算法详情失败:', err)
    ElMessage.error('添加算法失败')
  }
}

// addData: 保存数据到 datasetsList，并在 stage 中同时记录 datasetIds 与 datasetBrief（兼容）
async function addData () {
  if (!selectedData.value || !selectedDataVersion.value) {
    ElMessage.warning('请选择数据集与版本')
    return
  }
  try {
    const res = await getVersionDetail(selectedDataVersion.value)
    const detail = res.data.data || {}
    const dataOption = dataOptions.value.find(ds => ds.id === selectedData.value) || {}
    const datasetName = dataOption.d_name || dataOption.name || ''

    const dsObj = {
      dataset_id: selectedData,
      dataset_name: datasetName,
      id: detail.id,
      dv_number: detail.dv_number || detail.version_number,
      dv_name: detail.dv_name || detail.version_name,
      dv_description: detail.dv_description || detail.version_description,
      create_at: detail.create_at || detail.create_time || '',
      create_name: detail.create_name || '',
      dv_status: detail.dv_status || '未发布',
      dv_file_path: detail.dv_file_path || ''
    }

    // 保存到全局 datasets 列表
    pushUniqueById(datasetsList, dsObj)

    // 如果缺少阶段添加阶段
    if (!stages.value[activeStageIndex.value]) addStage()
    const stage = stages.value[activeStageIndex.value]
    // 防止 push 的时候报错（初始化）
    stage.datasetIds = stage.datasetIds || []
    stage.datasetBrief = stage.datasetBrief || []

    // 向阶段里添加信息（id 列表 + brief）
    if (!stage.datasetIds.includes(dsObj.id)) {
      stage.datasetIds.push(dsObj.id)
      stage.datasetBrief.push({
        id: dsObj.id,
        name: dsObj.dataset_name,
        version_number: dsObj.dv_number,
        version_name: dsObj.dv_name,
        description: dsObj.dv_description || ''
      })
    }

    ElMessage.success('数据已添加到当前阶段（资源列表已更新）')
  } catch (err) {
    console.error('获取数据集详情失败:', err)
    ElMessage.error('添加数据失败')
  }
}

// addInputModel: 把模型信息加入 modelsList，并在 stage 中 push inputModelIds / inputModelBrief
async function addInputModel () {
  if (!selectedInputModel.value || !selectedInputModelVersion.value) {
    ElMessage.warning('请选择模型与版本')
    return
  }
  try {
    const res = await modelAPI.getModelVersion(selectedInputModel.value, selectedInputModelVersion.value)
    const detail = res.data.data || {}
    const inputModelOption = inputModelOptions.value.find(im => im.id === selectedInputModel.value) || {}
    const inputModeltName = inputModelOption.m_name || inputModelOption.name || ''

    const inputObj = {
      // 保留 id/字段兼容你原来使用的命名，同时补充常用字段
      inputModel_id: selectedInputModelVersion.value,
      inputModel_name: inputModeltName,
      id: detail.id,
      version_number: detail.version_number,
      version_name: detail.version_name,
      version_description: detail.version_description,
      version_status: detail.version_status,
      create_at: detail.create_time || '',
      create_name: detail.create_name || '',
      metrics: detail.metrics || "",
      version_file_path: detail.version_file_path || ""
    }

    pushUniqueById(modelsList, inputObj)

    if (!stages.value[activeStageIndex.value]) addStage()
    const stage = stages.value[activeStageIndex.value]
    // 确保 push 时不为空
    stage.inputModelIds = stage.inputModelIds || []
    stage.inputModelBrief = stage.inputModelBrief || []

    if (!stage.inputModelIds.includes(inputObj.id)) {
      stage.inputModelIds.push(inputObj.id)
      stage.inputModelBrief.push({
        id: inputObj.id,
        name: inputObj.inputModel_name || inputObj.Model_name || inputObj.name,
        version_number: inputObj.version_number,
        version_name: inputObj.version_name
      })
    }

    ElMessage.success('基础模型已添加到当前阶段（资源列表已更新）')
  } catch (err) {
    console.error('获取模型详情失败:', err)
    ElMessage.error('添加基础模型失败')
  }
}

// 添加各个阶段产生的输出模型
function addOutputModel() {
  if (!newModel.value.outputModel_name || !newModel.value.version_name) {
    ElMessage.warning("请填写完整的输出模型名称和版本号")
    return
  }
  const outObj = {
    model_id: "", // legacy
    Model_name: newModel.value.outputModel_name,
    id: Date.now(), // 临时 id，在后端创建模型版本时再替换真实 id
    version_number: '',
    version_name: newModel.value.version_name,
    version_description: newModel.value.version_description,
    create_at: new Date().toISOString(),
    create_name: "当前用户",
    version_status: newModel.value.status || '未发布',
    metrics: '',
    version_file_path: ''
  }

  pushUniqueById(modelsList, outObj)
  if (!stages.value[activeStageIndex.value]) addStage()
  const stage = stages.value[activeStageIndex.value]
  // 防止 push 时为空
  stage.outputModelIds = stage.outputModelIds || []
  stage.outputModelBrief = stage.outputModelBrief || []

  if (!stage.outputModelIds.includes(outObj.id)) {
    stage.outputModelIds.push(outObj.id)
    stage.outputModelBrief.push({
      id: outObj.id,
      name: outObj.Model_name || outObj.outputModel_name,
      version_number: outObj.version_number,
      version_name: outObj.version_name
    })
  }

  ElMessage.success("生成模型占位已添加到当前阶段")
}

// 添加中间模型
function addMidModel() {
  if (!rawSelectedStage.value) {
    ElMessage.warning('请先选择一个阶段')
    return
  }

  // 构造一个简化的模型对象
  const midModel = {
    id: Date.now(), // 临时唯一ID
    outputModel_name: newMidModel.value.outputModel_name || '未命名模型',
    version_number: '-', // 中间态不需要真实版本号
    version_description: newMidModel.value.version_description || '中间模型',
    version_name:"",
    create_at: new Date().toISOString().slice(0,19).replace('T',' '),
    metrics: '-',
    file_path: ""
  }

  // 放进当前阶段的 outputModels（如果不存在则初始化）
  if (!stages.value[activeStageIndex.value]) addStage()
  const stage = stages.value[activeStageIndex.value]
  // 同步加进全局
  pushUniqueById(modelsList, midModel)
  // 防止 push 时为空
  stage.outputModelIds = stage.outputModelIds || []
  stage.outputModelBrief = stage.outputModelBrief || []
  //将中间件加入阶段中
  if (!stage.outputModelIds.includes(midModel.id)) {
    stage.outputModelIds.push(midModel.id)
    stage.outputModelBrief.push({
      id: midModel.id,
      name: midModel.Model_name || midModel.outputModel_name,
      version_number: midModel.version_number,
      version_name: midModel.version_name
    })
  }

  // 清空输入框
  newMidModel.value.outputModel_name = ''
  newMidModel.value.version_description = ''
  ElMessage.success('中间模型已添加')
}

// ---------------- 添加已有算法----------------
function addAlgoFromUsed () {
  const stage = stages.value[activeStageIndex.value]
  if (!stage) {
    ElMessage.warning('请先选择一个阶段')
    return
  }
  if (!selectedAlgoFromUsed.value) {
    ElMessage.warning('请选择已有算法')
    return
  }

  const algoObj = algorithmsList.value.find(a => a.id === selectedAlgoFromUsed.value)
  if (!algoObj) {
    ElMessage.warning('未找到所选算法资源，请刷新资源列表后重试')
    return
  }

  // 写入字段：algoId + algoBrief（
  stage.algoId = algoObj.id
  stage.algoBrief = {
    id: algoObj.id,
    name: algoObj.algo_name || algoObj.name || algoObj.title || '',
    version_number: algoObj.version_number || algoObj.version || '',
    version_name: algoObj.version_name || ''
  }

  ElMessage.success('已将已有算法绑定到当前阶段')
}


// ---------------- 添加已有数据 ----------------
function addDataFromUsed () {
  const stage = stages.value[activeStageIndex.value]
  if (!stage) {
    ElMessage.warning('请先选择一个阶段')
    return
  }
  if (!selectedDataFromUsed.value) {
    ElMessage.warning('请选择已有数据')
    return
  }

  const ds = datasetsList.value.find(d => d.id === selectedDataFromUsed.value)
  if (!ds) {
    ElMessage.warning('未找到所选数据资源，请刷新资源列表后重试')
    return
  }

  // 确保阶段字段存在，防止出现push错误
  stage.datasetIds = stage.datasetIds || []
  stage.datasetBrief = stage.datasetBrief || []

  // 使用资源的 id 字段
  if (!stage.datasetIds.includes(ds.id)) {
    stage.datasetIds.push(ds.id)
    stage.datasetBrief.push({
      id: ds.id,
      name: ds.dataset_name || ds.d_name || ds.name || '',
      version_number: ds.dv_number || ds.version_number || ds.version || '',
      version_name: ds.dv_name || ds.version_name || '',
      description: ds.dv_description || ds.version_description || ds.description || ''
    })
    ElMessage.success('已将已有数据添加到当前阶段')
  } else {
    ElMessage.info('该数据已存在于当前阶段，未重复添加')
  }
}


// ---------------- 添加已有基础模型 ----------------
function addInputModelFromUsed () {
  const stage = stages.value[activeStageIndex.value]
  if (!stage) {
    ElMessage.warning('请先选择一个阶段')
    return
  }
  if (!selectedInputModelFromUsed.value) {
    ElMessage.warning('请选择已有模型')
    return
  }

  const m = modelsList.value.find(x => x.id === selectedInputModelFromUsed.value)
  if (!m) {
    ElMessage.warning('未找到所选模型资源，请刷新资源列表后重试')
    return
  }

  // 确保阶段字段存在
  stage.inputModelIds = stage.inputModelIds || []
  stage.inputModelBrief = stage.inputModelBrief || []

  if (!stage.inputModelIds.includes(m.id)) {
    stage.inputModelIds.push(m.id)
    stage.inputModelBrief.push({
      id: m.id,
      name: m.inputModel_name || m.Model_name || m.outputModel_name || m.name || '',
      version_number: m.version_number || m.version || '',
      version_name: m.version_name || ''
    })
    ElMessage.success('已将已有基础模型添加到当前阶段')
  } else {
    ElMessage.info('该模型已存在于当前阶段，未重复添加')
  }
}


// 删除函数
function removeDatasetFromStage(arg1, arg2) {
  //要删除的索引的判断
  let stageIdx, idx
  if (arg2 === undefined) { idx = arg1; stageIdx = activeStageIndex.value } else { stageIdx = arg1; idx = arg2 }
  if (!stages.value[stageIdx]) return
  //确定要删除的阶段
  const stage = stages.value[stageIdx]

  // 否则尝试从 ids/brief 中移除（idx 是在展示数组中的 index）
  if (Array.isArray(stage.datasetIds) && stage.datasetIds.length) {
    const removedId = stage.datasetIds.splice(idx,1)
    if (removedId && removedId[0] && Array.isArray(stage.datasetBrief)) {
      // 找到 brief 中对应 id 的位置并移除（如果存在）
      const pos = stage.datasetBrief.findIndex(b => b.id === removedId[0])
      if (pos >= 0) stage.datasetBrief.splice(pos,1)
    } else if (Array.isArray(stage.datasetBrief)) {
      // 如果 brief 长度与 id 顺序一致且 idx 有效，则直接按 idx 删除 brief
      if (stage.datasetBrief[idx]) stage.datasetBrief.splice(idx,1)
    }
    ElMessage.success('数据已从阶段移除')
    return
  }

  ElMessage.warning('未找到可删除的数据条目')
}

// 删除基础模型（兼容 full list 或 ids/brief）
function removeInputModelFromStage(arg1, arg2) {
  let stageIdx, idx
  if (arg2 === undefined) { idx = arg1; stageIdx = activeStageIndex.value } else { stageIdx = arg1; idx = arg2 }
  if (!stages.value[stageIdx]) return
  const stage = stages.value[stageIdx]

  if (Array.isArray(stage.inputModelIds) && stage.inputModelIds.length) {
    const removedId = stage.inputModelIds.splice(idx,1)
    if (removedId && removedId[0] && Array.isArray(stage.inputModelBrief)) {
      const pos = stage.inputModelBrief.findIndex(b => b.id === removedId[0])
      if (pos >= 0) stage.inputModelBrief.splice(pos,1)
      else if (stage.inputModelBrief[idx]) stage.inputModelBrief.splice(idx,1)
    }
    ElMessage.success('基础模型已从阶段移除')
    return
  }

  ElMessage.warning('未找到可删除的基础模型')
}

// 删除输出模型（兼容 full list 或 ids/brief）
function removeOutputModelFromStage(arg1, arg2) {
  let stageIdx, idx
  if (arg2 === undefined) { idx = arg1; stageIdx = activeStageIndex.value } else { stageIdx = arg1; idx = arg2 }
  if (!stages.value[stageIdx]) return
  const stage = stages.value[stageIdx]

  if (Array.isArray(stage.outputModelIds) && stage.outputModelIds.length) {
    const removedId = stage.outputModelIds.splice(idx,1)
    if (removedId && removedId[0] && Array.isArray(stage.outputModelBrief)) {
      const pos = stage.outputModelBrief.findIndex(b => b.id === removedId[0])
      if (pos >= 0) stage.outputModelBrief.splice(pos,1)
      else if (stage.outputModelBrief[idx]) stage.outputModelBrief.splice(idx,1)
    }
    ElMessage.success('生成模型已从阶段移除')
    return
  }

  ElMessage.warning('未找到可删除的生成模型')
}

// ================= runExperiment =================
async function runExperiment() {
  if (!stages.value || stages.value.length === 0) {
    ElMessage.warning('请先添加至少一个阶段')
    return
  }
  try {
    const payload = {
      experimentId: experimentId,
      versionId: versionId,
      experimentName: experimentName,
      versionName: versionName,
      description: description,
      owner_type: ownerType,
      owner_id: "2",
      create_name: "张三",
      create_by: "4",
      stages: stages.value,
      algorithms: algorithmsList.value, // 资源表：算法完整信息
      datasets: datasetsList.value,     // 资源表：数据完整信息
      models: modelsList.value          // 资源表：模型完整信息（包含占位）
    }

    console.log('即将提交的实验流水线 payload:', payload)
    const res = await api.post('/experiments/experiments/run', payload)
    ElMessage.success('实验运行已提交！任务ID: ' + (res.data.taskId || '无'))
  } catch (err) {
    console.error('运行实验失败:', err)
    ElMessage.error('运行实验失败，请检查配置或稍后重试')
  }
}

// downloadModelFile 保留不变
async function downloadModelFile(model) {
  if (!model || !model.id) {
    ElMessage.warning("模型信息不完整，无法下载")
    return
  }
  try {
    const res = await api.get(`/models/download/${model.id}`, {
      responseType: 'blob'
    })
    const blob = new Blob([res.data])
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${model.inputModel_name || model.outputModel_name || model.name || 'model'}_${model.version_number || 'v'}.pkl`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success("模型文件下载成功")
  } catch (err) {
    console.error("下载模型文件失败:", err)
    ElMessage.error("下载模型文件失败，请稍后重试")
  }
}
</script>

<style scoped>
/* 顶部面包屑加分隔背景 */
.breadcrumb {
  padding: 8px 0;
  margin-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
  font-size: 13px;
  color: #666;
}
/* 标题条：新增 vs 详情 */
.header-box {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-radius: 8px;
  margin-bottom: 12px;
}
.header-box .title {
  font-size: 18px;
  font-weight: 600;
}
.header-box.add-mode {
  background: #f0f7ff;
  border: 1px solid #d0e4ff;
  color: #1d4ed8;
}
.header-box.detail-mode {
  background: #f9f9f9;
  border: 1px solid #e5e7eb;
  color: #374151;
}
.version-badge {
  font-size: 13px;
  color: #555;
  padding: 2px 6px;
  background: #f3f4f6;
  border-radius: 4px;
}
/* 三栏整体布局保持 */
.three-col-layout {
  display: flex;
  gap: 16px;
  align-items: flex-start;
  margin-top: 16px;
}
/* 中间 collapse 算法脚本区域稍微突出 */
.script-box {
  margin-top: 12px;
  padding: 10px;
  background: #fafafa;
  border: 1px dashed #d1d5db;
  border-radius: 6px;
}
.script-box h5 {
  margin: 0 0 6px 0;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
}

/* 三栏整体布局 */
.three-col-layout {
  display: flex;
  gap: 16px;
  align-items: flex-start;
  margin-top: 16px;
}

/* 滚动容器保持默认滚动 */
:deep(.stage-scroll) {
  height: calc(100vh - 240px);
  overflow: auto;
  padding-right: 6px;
  box-sizing: border-box;
}

/* 左列容器外观 */
:deep(.left-col) {
  width: 22%;
  min-width: 220px;
  max-height: calc(100vh - 200px);
  background: #fff;
  border-radius: 8px;
  padding: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
  display:flex;
  flex-direction:column;
  box-sizing: border-box;
}
:deep(.stage-menu) {
  width: 100%;
  padding: 0;
  margin: 0;
  box-sizing: border-box;
}
/* 每个菜单项最小样式：内边距统一、单行显示 */
:deep(.stage-menu .el-menu-item) {
  display: flex !important;
  align-items: center;
  padding: 8px 12px !important;
  box-sizing: border-box;
  white-space: nowrap;          /* 禁止换行，防止撑高 */
  overflow: hidden;
}
/* 主行容器：左右两部分，左侧伸展，右侧固定 */
.stage-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  gap: 8px;
  box-sizing: border-box;
}

/* 左侧：阶段 + 算法名 */
.stage-left {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;            /* 触发 flex 内文本溢出处理 */
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

/* 阶段 label */
.stage-label {
  font-weight: 600;
  color: #1f2d3d;
  font-size: 13px;
  flex: 0 0 auto;
}

/* 算法文本（可截断） */
.stage-algo {
  color: #4b5563;
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  min-width: 0;
  flex: 1 1 auto;
}
.detail-section {
  margin-top: 8px;
  padding: 10px;
  background: #fff;
  border: 1px solid #ebeef5;
  border-radius: 4px;
}
.script-box {
  margin-top: 12px;
}
/* 右侧信息固定显示，不换行 */
.stage-right {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 8px;
  color: #6b7280;
  font-size: 12px;
}

/* 分隔符样式 */
.stage-right .sep {
  color: #e6e6e6;
}

/* 高亮/激活模式使用 el-menu 默认 is-active，补一点视觉效果 */
:deep(.stage-menu .el-menu-item.is-active) {
  background: linear-gradient(90deg,#f0f7ff,#ffffff) !important;
  border-radius: 6px;
}

/* 保证极端窄屏时仍然不换行 */
@media (max-width: 720px) {
  :deep(.left-col) { min-width: 200px; }
  :deep(.stage-menu .el-menu-item) { padding: 6px 8px !important; }
}
/* 中列 */
.middle-col {
  width: 52%;
  min-width: 520px;
  background: #fff;
  border-radius: 8px;
  padding: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.middle-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; }
.stage-actions { display:flex; gap:8px; align-items:center; }
.stage-detail { padding-top: 6px; }
.detail-row { display:flex; gap:12px; align-items:flex-start; }
.detail-left { flex: 1; min-width:220px; }
.detail-right { flex: 1; }

/* 右列 */
.right-col {
  width: 24%;
  min-width: 240px;
  background: #fff;
  border-radius: 8px;
  padding: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
  display:flex;
  flex-direction:column;
  gap:12px;
}
.op-card { width:100%; }
.op-block { margin-bottom: 6px; }
.op-row { display:flex; gap:8px; }

/* 全局样式调整 */
.empty-note { color:#999; padding:12px 8px; border:1px dashed #eee; border-radius:6px; background:#fafafa }
.left-footer { margin-top:auto; display:flex; justify-content:center; padding-top:8px; }

/* 保留你原有样式片段（不会冲突） */
:deep(.info-wrapper .el-collapse-item) {
  margin-bottom: 16px;
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 6px rgba(0,0,0,0.05);
}
</style>