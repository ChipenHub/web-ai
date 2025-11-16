<template>
  <section class="content">
    <div class="panel">

      <!-- 顶部 -->
      <div class="panel-header">
        <div class="panel-title">平台可视化 · 配置面板</div>
        <div class="actions">
          <button class="btn primary" @click="saveFile">保存</button>
          <button class="btn ghost" @click="goRunProcess">查看运行过程</button>
          <button class="btn info" @click="goDetail">点击对比实验详情</button>
        </div>
      </div>

      <!-- Tabs -->
      <div class="config-tabs">
        <div class="tab" :class="{active:activeTab==='pipeline'}" @click="activeTab='pipeline'">流水线配置</div>
        <div class="tab" :class="{active:activeTab==='param'}" @click="activeTab='param'">参数配置</div>
        <div class="tab" :class="{active:activeTab==='algo'}" @click="activeTab='algo'">选择算法</div>
        <div class="tab" :class="{active:activeTab==='dataset'}" @click="activeTab='dataset'">数据集选择</div>
      </div>

      <!-- 工具栏 -->
      <div v-if="activeTab!=='dataset' && activeTab!=='algo'" class="panel-toolbar">
        <label for="format">文件格式：</label>
        <select id="format" class="select" v-model="selectedFormat">
          <option value="yaml">YAML（.yml / .yaml）</option>
          <option value="json">JSON（.json）</option>
          <option value="toml">TOML（.toml）</option>
          <option value="ini">INI（.ini）</option>
          <option value="py">Python（.py）</option>
        </select>
        <button class="btn" @click="loadTemplate">从模板创建</button>
        <button class="btn" @click="runScript">运行脚本</button>
      </div>

      <!-- 编辑器 -->
      <div v-show="activeTab!=='dataset' && activeTab!=='algo'" class="editor-wrapper">
        <QuillEditor
          v-model:content="textForEditor"
          content-type="text"
          theme="snow"
          class="editor"
        />
      </div>

      <!-- 算法选择 Tab -->
      <div v-show="activeTab==='algo'" class="algo-wrapper">
        <h3>算法管理</h3>
        <div class="algo-search-wrapper">
          <input type="text" class="algo-input" placeholder="输入算法ID" v-model="algoId"/>
          <input type="text" class="algo-input" placeholder="输入算法版本ID" v-model="algoVersionId"/>
          <button class="btn primary" @click="fetchAlgoDetail">获取算法详情</button>
        </div>

        <!-- 显示算法脚本 -->
        <div v-show="algoEditorContent" class="editor-wrapper mt-2">
          <QuillEditor
            v-model:content="algoEditorContent"
            content-type="text"
            theme="snow"
            class="editor"
          />
        </div>
        <!-- 多个算法循环展示 -->
        <!-- <div v-for="(algo, i) in algos" :key="i" class="editor-wrapper mt-2">
          <h4>算法 {{ algo.meta.version_name || algo.meta.id }}</h4>
          <QuillEditor v-model:content="algo.content" content-type="text" theme="snow" class="editor"/>
        </div> -->
      </div>
      

      <!-- 数据选择 Tab -->
      <div v-show="activeTab==='dataset'" class="dataset-wrapper">
        <h3>算法管理</h3>
        <div class="algo-search-wrapper">
          <input type="text" class="algo-input" placeholder="输入数据ID" v-model="DataId"/>
          <input type="text" class="algo-input" placeholder="输入数据版本ID" v-model="DataVersionId"/>
          <button class="btn primary" @click="fetchDataDetail">获取算法详情</button>
        </div>

        <!-- 显示算法脚本 -->
        <div v-show="DataEditorContent" class="editor-wrapper mt-2">
          <QuillEditor
            v-model:content="DataEditorContent"
            content-type="text"
            theme="snow"
            class="editor"
          />
        </div>
        <!-- 多个算法循环展示 -->
        <!-- <div v-for="(algo, i) in algos" :key="i" class="editor-wrapper mt-2">
          <h4>算法 {{ algo.meta.version_name || algo.meta.id }}</h4>
          <QuillEditor v-model:content="algo.content" content-type="text" theme="snow" class="editor"/>
        </div> -->
      </div>

    </div>
  </section>
</template>

<script setup>
import { ref, computed, watch, onMounted ,reactive} from "vue";
import { useRouter } from "vue-router";
import { useStore } from "vuex";
import api from "../../api";  
import { QuillEditor } from "@vueup/vue-quill";
import "@vueup/vue-quill/dist/vue-quill.snow.css";

const router = useRouter();
const store = useStore();

// --- Tabs & 编辑器 ---
const activeTab = ref("pipeline");
const selectedFormat = ref("yaml");
const editorContent = ref("");      // pipeline/param/metric
// 给每个配置 Tab 各自的内容“仓位”
const contents = reactive({
  pipeline: "",   // dvc.yaml
  param: "",      // params.yaml
  metric: ""      // metrics.json
});
// 算法输入框绑定
const algoId = ref("");           // 算法ID
const algoVersionId = ref("");    // 算法版本ID
const algoEditorContent = ref(""); // 显示算法内容
const algoMeta = ref(null);   // 存放除 script 外的元信息
// const algos = ref([]);

// 数据输入框绑定
const DataId = ref("");           // 算法ID
const DataVersionId = ref("");    // 算法版本ID
const DataEditorContent = ref(""); // 显示算法内容
const DataMeta = ref(null);   // 存放除 script 外的元信息

// --- 算法选择 ---
// 请求后端获取算法详情
// 请求后端获取算法详情
async function fetchAlgoDetail() {
  if (!algoId.value || !algoVersionId.value) {
    alert("请填写算法ID和版本ID");
    return;
  }
  try {
    // 注意这里使用路径参数而不是 query 参数
    const res = await api.get(`/algorithms/${algoId.value}/versions/${algoVersionId.value}`);

    const data = res.data;
    if (data.status === "success" && data.data) {

      const arr = data.data;
      // 根据你提供的返回值顺序自己做映射
      const algoObj = {
        id: arr[0],                     // 算法ID
        version_id: arr[1],             // 算法版本ID
        version_name: arr[2],           // 版本号
        version_description: arr[3],    // 描述
        created_by: arr[4],             // 创建者
        created_at: arr[5],             // 创建时间
        algorithm_script: arr[6]        // 脚本内容
      };
      // 假设返回的 version 对象里有 script 字段
      const { algorithm_script, ...meta } = algoObj;
      algoMeta.value = meta;
      algoEditorContent.value = algorithm_script || "";
      alert(`成功获取算法 ${meta.version_name || algoId.value} 的详情`);
    } else {
      algoEditorContent.value = "";
      algoMeta.value = null;
      alert(data.message || "未找到算法脚本");
    }
  } catch (err) {
    console.error("获取算法详情失败:", err.response?.data || err.message);
    alert("获取算法详情失败，请检查控制台");
  }
}

// // --- 算法操作 ---
// async function addAlgo() {
//   if (!algoId.value || !algoVersionId.value) {
//     alert("请填写算法ID和版本ID");
//     return;
//   }
//   try {
//     const res = await api.get(`/algorithms/${algoId.value}/versions/${algoVersionId.value}`);
//     const arr = res.data.data;
//     const algoObj = {
//       meta: {
//         id: arr[0],
//         version_id: arr[1],
//         version_name: arr[2],
//         version_description: arr[3],
//         created_by: arr[4],
//         created_at: arr[5]
//       },
//       content: arr[6] || ""
//     };
//     algos.value.push(algoObj);
//     algoId.value = "";
//     algoVersionId.value = "";
//     alert(`成功添加算法 ${algoObj.meta.version_name || algoObj.meta.id}`);
//   } catch(err) {
//     console.error(err);
//     alert("获取算法失败");
//   }
// }

// --- 数据选择 ---
// 请求后端获取数据详情
// 请求后端获取数据详情
async function fetchDataDetail() {
  if (!DataId.value || !DataVersionId.value) {
    alert("请填写数据ID和版本ID");
    return;
  }

  try {
    // 注意这里使用路径参数而不是 query 参数
    const res = await api.get(`/data/${DataId.value}/versions/${DataVersionId.value}`);

    const data = res.data;
    if (data.status === "success" && data.data) {
      
      const arr = data.data;
      // 根据你提供的返回值顺序自己做映射
      const dataObj = {
        id: arr[0],                     // 算法ID
        version_id: arr[1],             // 算法版本ID
        version_name: arr[2],           // 版本号
        version_description: arr[3],    // 描述
        created_by: arr[4],             // 创建者
        created_at: arr[5],             // 创建时间
        algorithm_script: arr[6]        // 脚本内容
      };

      // 假设返回的 version 对象里有 script 字段
      const { Data_script, ...meta } = dataObj;
      DataMeta.value = meta;
      DataEditorContent.value = data.data.algorithm_script || "";
      alert(`成功获取算法 ${meta.version_name || DataId.value} 的详情`);

    } else {
      DataEditorContent.value = "";
      DataMeta.value = null;
      alert(data.message || "未找到算法脚本");
    }
  } catch (err) {
    console.error("获取算法详情失败:", err.response?.data || err.message);
    alert("获取算法详情失败，请检查控制台");
  }
}

// --- Vuex 数据 ---
const versionInfo = computed(() => store.getters.getVersionInfo || {});
const filesData = computed(() => versionInfo.value.files || {});

// --- 切换 Tab 时加载一次 ---
const textForEditor = computed({
  get() {
    if (activeTab.value === "pipeline") return contents.pipeline;
    if (activeTab.value === "param")    return contents.param;
    if (activeTab.value === "metric")   return contents.metric;
    return ""; // 其它 tab 不使用这个编辑器
  },
  set(val) {
    if (activeTab.value === "pipeline") contents.pipeline = val;
    if (activeTab.value === "param")    contents.param    = val;
    if (activeTab.value === "metric")   contents.metric   = val;
  }
});

// fileData改变时切换编辑器
watch(filesData, (fd) => {
  contents.pipeline = fd["dvc.yaml"]     ?? "";
  contents.param    = fd["params.yaml"]  ?? "";
  contents.metric   = fd["metrics.json"] ?? "";
  algoEditorContent.value = fd["train.py"]      ?? "";
  DataEditorContent.value = fd["data.csv.dvc"]  ?? "";
}, { immediate: true });

// --- 文件操作 ---
function loadTemplate(){
  if(activeTab.value==="algo") algoEditorContent.value = "# 新算法模板\n";
  else editorContent.value = "# 新配置模板\n";
}

function saveFile(){
  const val = activeTab.value==="algo" ? algoEditorContent.value : editorContent.value;
  const blob = new Blob([val], {type:"text/plain;charset=utf-8"});
  const ext = selectedFormat.value;
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = `config.${ext}`;
  link.click();
  URL.revokeObjectURL(link.href);
}

// --- 运行 / 提交 ---
function runScript() {
  const experiment_name = store.getters.getSelectedExperiment.experiment_name
  const version_id = store.getters.getSelectedExperiment.version_id
  const parebt_version_id = store.getters.getSelectedExperiment.parent_version_id
  const payload = {
    experiment_name: experiment_name,   // 可替换为实际选择
    version_id: version_id,
    parent_version_id: parebt_version_id || null,
    algorithm: {
      ...(algoMeta.value || {}),  // 元信息直接展开
    },

    dataset: {
      ...(DataMeta.value || {}),  // 元信息直接展开 
    },
    files: {
      "dvc.yaml":      contents.pipeline,
      "params.yaml":   contents.param,
      "metrics.json":  contents.metric,
      "train.py":      algoEditorContent.value,
      "data.csv.dvc":  DataEditorContent.value
      // ...algos.value.reduce((acc,a,i)=>{acc[`train_${i+1}.py`]=a.content; return acc;}, {}),
      // ...datasets.value.reduce((acc,d,i)=>{acc[`data_${i+1}.dvc`]=d.content; return acc;}, {})
    }
  };

  api.post("/train/pipeline/run", payload)
    .then(res => {
      console.log("运行成功:", res.data);
      alert("运行成功！");
    })
    .catch(err => {
      console.error("运行失败:", err.response?.data || err.message);
      alert("运行失败，请检查控制台");
    });
}

// --- 页面跳转 ---
function goDetail(){ router.push("/run-detail"); }
function goRunProcess(){ router.push("/run-process"); }

</script>

<style>
/* 样式保持原样 */
.content{display:flex;flex-direction:column;gap:20px}
.panel{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);box-shadow:var(--shadow);overflow:hidden}
.panel-header{padding:14px 16px;background:linear-gradient(180deg,#ffffff,var(--blue-50));border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;gap:12px}
.panel-title{font-weight:600;color:#0f172a}
.actions{display:flex;gap:8px}
.btn.info{background:#2563eb;color:#fff;border:none}
.config-tabs{display:flex;gap:8px;padding:10px 12px;border-bottom:1px solid var(--border);background:#fff}
.tab{padding:8px 12px;border-radius:10px;cursor:pointer;font-size:13px;background:#fff;border:1px solid var(--border);color:#0f172a;transition:.15s}
.tab:hover{background:var(--blue-50)}
.tab.active{background:var(--blue-100);border-color:var(--blue-300);box-shadow:inset 0 0 0 2px rgba(102,179,255,.35);font-weight:600}
.panel-toolbar{display:flex;align-items:center;gap:12px;padding:12px 16px;background:#fff;border-bottom:1px solid var(--border);flex-wrap:wrap}
.select{padding:8px 10px;border-radius:10px;border:1px solid var(--border);background:#fff;min-width:160px}
.editor-wrapper{min-height:360px;padding:8px 16px;background:#fbfdff;border-bottom:1px solid var(--border)}
.editor{height:100%;min-height:360px;border:1px solid var(--border);border-radius:8px;padding:8px}

/* 数据集选择 */
.dataset-wrapper{padding:16px;background:#fff}
.dataset-list{list-style:none;padding:0;margin:0;display:flex;flex-direction:column;gap:8px}
.dataset-list li{padding:10px 12px;border:1px solid var(--border);border-radius:10px;cursor:pointer;transition:.15s}
.dataset-list li:hover{background:var(--blue-50)}
.dataset-list li.active{border-color:var(--blue-400);background:#f0f7ff}
.ds-name{font-weight:600}
.ds-meta{font-size:12px;color:var(--muted)}
.ds-detail{margin-top:10px;font-size:14px;color:#0f172a}

/* 算法选择 */
.algo-wrapper{padding:16px;background:#fff;display:flex;flex-direction:column;gap:12px}
.algo-search-wrapper{display:flex;gap:8px;align-items:center;margin-bottom:12px}
.algo-input{padding:8px 12px;border-radius:6px;border:1px solid var(--border);flex:1}
</style>
