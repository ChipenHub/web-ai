<template>
  <div class="pytorch-config-script">
    <div class="header">
      <h3>训练脚本 — 基于 YAML 配置实时生成</h3>
      <div class="actions">
        <el-button type="primary" size="small" @click="emitApply">应用到阶段</el-button>
        <el-button size="small" @click="resetConfig">恢复默认配置</el-button>
      </div>
    </div>

    <div class="two-col">
      <div class="left">
        <h4>配置（YAML）</h4>
        <CodeBlock
          v-model:code="configText"
          language="yaml"
          :editable="true"
          class="code-box"
        />
        <div class="note">
          支持字段：batch_size, lr, epochs, dataset_path, model_path, normalize_mean, normalize_std, log_interval
        </div>
      </div>

      <div class="right">
        <h4>生成的可运行脚本</h4>
        <CodeBlock
          :code="finalScript"
          language="python"
          :editable="false"
          class="code-box"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import CodeBlock from './CodeBlock.vue'
import yaml from 'js-yaml'

// 父组件可以传 trainStep 方法（字符串）
const props = defineProps({
  initialConfig: { type: String, default: '' },
  trainStep: { type: String, default: '' }   // 新增
})

const emit = defineEmits(['applyScript'])

const defaultConfig = `data:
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
  optimizer: "SGD"
  loss_fn: "CrossEntropyLoss"

metrics:
  - accuracy
  - loss
`

const configText = ref(props.initialConfig || defaultConfig)
const finalScript = ref('')

function buildScriptFromConfig(text) {
  let params = {}
  try { params = yaml.load(text) || {} } catch { params = {} }

  const hp = params.hyperparams || {}
  const batch_size = hp.batch_size || 64
  const lr = hp.lr || 0.01
  const epochs = hp.epochs || 5
  const log_interval = hp.log_interval || 100

  const dataCfg = params.data || {}
  const dataset_path = dataCfg.dataset_path || null
  const model_path = dataCfg.model_path || null
  const mean = dataCfg.normalize_mean ?? 0.1307
  const std = dataCfg.normalize_std ?? 0.3081

  const metrics = params.metrics || []

  // 数据加载
  const datasetLoading = dataset_path
    ? `from torchvision import datasets, transforms
from torch.utils.data import random_split, DataLoader

transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((${mean},), (${std},))
])
full_dataset = datasets.MNIST(root="${dataset_path}", train=True, download=True, transform=transform)
train_size = int(0.8 * len(full_dataset))
test_size = len(full_dataset) - train_size
train_dataset, test_dataset = random_split(full_dataset, [train_size, test_size])
train_loader = DataLoader(train_dataset, batch_size=${batch_size}, shuffle=True)
test_loader = DataLoader(test_dataset, batch_size=${batch_size}, shuffle=False)`
    : `raise ValueError("必须在配置文件中提供 dataset_path")`

  // 模型加载
  const modelLoading = model_path
    ? `model = torch.load(r"${model_path}")
print("Loaded model from ${model_path}")`
    : `raise ValueError("必须在配置文件中提供 model_path")`

  // 自定义训练步骤（来自 props 或默认）
  const trainStepFn = props.trainStep
    ? props.trainStep
    : `def train_step(data, target, model, criterion, optimizer):
    optimizer.zero_grad()
    output = model(data)
    loss = criterion(output, target)
    loss.backward()
    optimizer.step()
    return loss`

  // 测试阶段
  let testCode = ""
  if (metrics.length > 0) {
    testCode += `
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

`
    if (metrics.includes("accuracy")) {
      testCode += `accuracy = correct / total
print("Test Accuracy:", accuracy)\n`
    }
    if (metrics.includes("loss")) {
      testCode += `avg_loss = test_loss / total
print("Test Loss:", avg_loss)\n`
    }
  }

  return `import torch
import torch.nn as nn
import torch.optim as optim

${datasetLoading}

${modelLoading}

optimizer = optim.SGD(model.parameters(), lr=${lr})
criterion = nn.CrossEntropyLoss()

# 训练步骤方法
${trainStepFn}

# 训练循环
for epoch in range(${epochs}):
    model.train()
    for batch_idx, (data, target) in enumerate(train_loader):
        loss = train_step(data, target, model, criterion, optimizer)
        if batch_idx % ${log_interval} == 0:
            print(f"Epoch {epoch+1}/${epochs}, Step {batch_idx}, Loss: {loss.item():.4f}")

${testCode}
# 保存模型
save_path = "trained_model.pth"
torch.save(model.state_dict(), save_path)
print(f"模型已保存到 {save_path}")`
}

watch(configText, v => { finalScript.value = buildScriptFromConfig(v) }, { immediate: true })

function emitApply() {
  emit('applyScript', { script: finalScript.value, config: configText.value })
}
function resetConfig() { configText.value = defaultConfig }
</script>


<style scoped>
.pytorch-config-script {
  padding: 16px;
  width: 100%;
  box-sizing: border-box;
}

/* Header 样式 */
.header {
  display:flex;
  justify-content:space-between;
  align-items:center;
  flex-wrap: wrap;
  margin-bottom: 12px;
}
.header h3 { margin:0; font-size: 1.2em; }
.actions { display:flex; gap: 8px; flex-wrap: wrap; }

/* 两列固定比例布局 */
.two-col {
  display:flex;
  gap:36px;
  width: 100%;
}
.left { flex: 0 0 45%; display:flex; flex-direction:column; }
.right { flex: 0 0 55%; display:flex; flex-direction:column; }

/* 文本框样式 - 滚动在内部，不在父容器 */
.code-box {
  height: 100%;
  min-height: 540px; /* 左右统一高度，可调整 */
  max-height: 600px;
  border-radius: 6px;
  font-family: 'Fira Code', monospace;
  font-size: 13px;
  margin-top: 4px;
}

/* 提示文本 */
.note {
  font-size:12px;
  color:#666;
  margin-top:38px;
}
</style>
