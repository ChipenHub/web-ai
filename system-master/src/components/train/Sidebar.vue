<template>
  <aside class="sidebar">
    <!-- 顶部 -->
    <div class="sidebar-header">
      <div class="title">{{ isDetailView ? currentExperiment.name + " · 版本" : "实验" }}</div>
      <div class="actions" v-if="!isDetailView">
        <button class="btn">导入</button>
        <button class="btn primary" @click="showCreateExp = true">新建实验</button>
      </div>
      <div class="actions" v-else>
        <button class="btn" @click="backToExperiments">返回实验</button>
        <button class="btn primary" @click="showCreateVer = true">新建版本</button>
        <button class="btn primary" @click="goToVersionDetail">版本详情</button>
      </div>
    </div>

    <!-- 搜索框 -->
    <div class="exp-search">
      <input type="text" placeholder="搜索" v-model="searchQuery" />
    </div>

    <!-- 实验列表 -->
    <div class="exp-list" v-if="!isDetailView">
      <div class="exp-group">
        <div class="group-title">我的实验</div>
        <div
          v-for="exp in filteredExperiments"
          :key="exp.id"
          class="exp-item"
          @click="openExperiment(exp)"
        >
          <div class="top">
            <div class="exp-name">{{ exp.name }}</div>
            <div class="badges">
              <span class="badge blue">{{ exp.latestVersion }}</span>
              <span class="badge green" v-if="exp.status === 'success'">运行通过</span>
              <span class="badge" v-else>草稿</span>
            </div>
          </div>
          <div class="meta">最后更新：{{ exp.updated }} · 负责人：{{ exp.owner }}</div>
        </div>
      </div>
    </div>

    <!-- 版本列表 -->
    <div class="exp-list" v-else>
      <div class="exp-group">
        <div class="group-title">版本列表</div>
        <div
          v-for="ver in currentExperiment.versions"
          :key="ver.id"
          class="exp-item"
          @click="selectVersion(ver)"
        >
          <div class="top">
            <div class="exp-name">{{ ver.name }}</div>
            <div class="badges">
              <span class="badge blue">{{ ver.version }}</span>
              <span class="badge green" v-if="ver.status === 'success'">运行通过</span>
              <span class="badge" v-else>草稿</span>
            </div>
          </div>
          <div class="meta">最后更新：{{ ver.updated }}</div>
        </div>
      </div>
    </div>

    <!-- 新建实验浮窗 -->
    <div v-if="showCreateExp" class="modal-overlay">
      <div class="modal">
        <h3>新建实验</h3>
        <div class="form">
          <label>实验名称</label>
          <input v-model="newExperiment.name" placeholder="请输入实验名称" />

          <label>实验描述</label>
          <textarea v-model="newExperiment.desc" placeholder="请输入描述"></textarea>

          <label>标签</label>
          <input v-model="newExperiment.tag" placeholder="如：推荐/分类" />

          <label>负责人</label>
          <input v-model="newExperiment.owner" placeholder="负责人" />
        </div>
        <div class="modal-actions">
          <button class="btn" @click="showCreateExp = false">取消</button>
          <button class="btn primary" @click="createExperiment">确认</button>
        </div>
      </div>
    </div>

    <!-- 新建版本浮窗 -->
    <div v-if="showCreateVer" class="modal-overlay">
      <div class="modal">
        <h3>新建版本</h3>
        <div class="form">
          <label>父实验</label>
          <input :value="currentExperiment?.name" disabled />

          <label>父版本</label>
          <select v-model="newVersion.parent">
            <option v-for="ver in currentExperiment.versions" :key="ver.id" :value="ver.version">
              {{ ver.version }}
            </option>
          </select>

          <label>新版本号</label>
          <input v-model="newVersion.version" placeholder="如 v1.4" />

          <label>元数据</label>
          <textarea v-model="newVersion.meta" placeholder="备注、配置等"></textarea>
        </div>
        <div class="modal-actions">
          <button class="btn" @click="showCreateVer = false">取消</button>
          <button class="btn primary" @click="createVersion">确认</button>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, onMounted } from "vue"
import { useRouter } from "vue-router"
import { useStore } from "vuex";
import api from "../../api"  // 你提供的 axios 实例

const router = useRouter()
const store = useStore();

// --- 状态 ---
const isDetailView = ref(false)
const currentExperiment = ref(null)
const searchQuery = ref("")
const showCreateExp = ref(false)
const showCreateVer = ref(false)

// --- 表单数据 ---
const newExperiment = ref({ name: "", desc: "", tag: "", owner: "" })
const newVersion = ref({ parent: "", version: "", meta: "" })

// --- 实验列表 ---
const experiments = ref([])

const fetchExperiments = async () => {
  try {
    const res = await api.get("/train/experiment/list")
    const resneo4j = await api.get("/train_models/experimentslist")
    experiments.value = res.data.experiments.map(exp => ({
      id: exp.experiment_name,
      name: exp.experiment_name,
      latestVersion: exp.metadata?.latest_message || "v0.1",
      status: "unpublished",
      updated: exp.metadata?.latest_commit_time?.slice(0, 10) || exp.created_at?.slice(0, 10),
      owner: "未知",
      versions: []
    }))
  } catch (err) {
    console.error(err)
  }
}

// 搜索过滤
const filteredExperiments = computed(() => {
  if (!searchQuery.value) return experiments.value
  return experiments.value.filter(e => e.name.includes(searchQuery.value))
})

// 点击实验 → 获取版本列表
const openExperiment = async (exp) => {
  currentExperiment.value = exp
  // 提交到 Vuex
  store.dispatch("updateSelectedExperiment", {
    experiment_name: currentExperiment.value.name,
    version_id: ""
  });

  isDetailView.value = true

  try {
    const res = await api.get("/train/experiment/version/list", { params: { experiment_name: exp.name } })
    const resneo4j = await api.get("/train_models/versionslist", { params: { experiment_name: exp.name } })
    currentExperiment.value.versions = res.data.versions.map(v => ({
      id: v.version_id,
      name: v.version_id,
      version: v.version_id,
      status: "unpublished",
      updated: v.created_at
    }))
  } catch (err) {
    console.error(err)
  }
}

//点击跳转到指定版本
const selectVersion = async (ver) => {
  if (!currentExperiment.value) return;

  try {
    // 1. 请求后端获取版本文件
    const res = await api.get("/train/experiment/files", {
      params: {
        experiment_name: currentExperiment.value.name,
        version_id: ver.version
      }
    })

    // 2. 提交到 Vuex（方便全局用）
    store.dispatch("updateSelectedExperiment", {
      experiment_name: currentExperiment.value.name,
      version_id: ver.version,
      files: res.data.files,   // 加上文件内容
      commit_id: res.data.commit_id
    });

    store.dispatch("updateVersionInfo", {
      experiment_name: currentExperiment.value.name,
      version_id: ver.version,
      files: res.data.files,   // 加上文件内容
      commit_id: res.data.commit_id
    });

    console.log(store.getters.getVersionInfo.files)
  

  } catch (err) {
    console.error(err)
    alert(err.response?.data?.error || "获取版本文件失败")
  }

  // 提交到 Vuex
  store.dispatch("updateSelectedExperiment", {
    experiment_name: currentExperiment.value.name,
    version_id: ver.version
  });

};


// 返回实验列表
const backToExperiments = () => {
  isDetailView.value = false
  currentExperiment.value = null
}

// 新建实验
const createExperiment = async () => {
  try {
    await api.post("/train/experiment/create", { 
      experiment_name: newExperiment.value.name,
      description: newExperiment.value.desc,
      tags: newExperiment.value.tag,     
      owner: newExperiment.value.owner
    })

    showCreateExp.value = false
    newExperiment.value = { name: "", desc: "", tag: "", owner: "" }
    await fetchExperiments()
  } catch (err) {
    console.error(err)
    alert(err.response?.data?.error || "创建实验失败")
  }
}

// 新建版本
const createVersion = async () => {
  if (!currentExperiment.value) return
  try {
    const res = await api.post("/train/experiment/version/create", {
      experiment_name: currentExperiment.value.name,
      version_id: newVersion.value.version,
      parent_version_id: newVersion.value.parent,
      metadata: { meta: newVersion.value.meta }
    })

    // 把返回值存入 Vuex
    store.dispatch("updateVersionInfo", res.data)

    store.dispatch("updateSelectedExperiment", {
      experiment_name: currentExperiment.value.name,
      version_id: newVersion.value.version,
      parent_version_id: newVersion.value.parent,
    });


    showCreateVer.value = false
    newVersion.value = { parent: "", version: "", meta: "" }

    // await openExperiment(currentExperiment.value) // 刷新版本列表

  } catch (err) {
    console.error(err)
    alert(err.response?.data?.error || "创建版本失败")
  }
}

// 跳转版本详情页
const goToVersionDetail = () => router.push("/trainingprocess")

// 页面加载时获取实验列表
onMounted(() => fetchExperiments())
</script>


<style>
:root{
  --blue-50:#f6fbff;
  --blue-100:#e6f2ff;
  --blue-300:#b3d4ff;
  --blue-400:#66b3ff;
  --blue-600:#000102;
  --border:#e5e7eb;
  --card:#fff;
  --muted:#6b7280;
  --shadow:0 6px 20px rgba(30,58,138,.08);
  --radius:12px;
}

/* Sidebar 样式 */
.sidebar {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-height: 76vh;
}
.sidebar-header {
  padding: 14px 16px;
  border-bottom: 1px solid var(--border);
  background: linear-gradient(180deg,#ffffff, var(--blue-50));
  display: flex;
  gap: 10px;
  align-items: center;
  justify-content: space-between;
}
.sidebar-header .title {
  font-size: 16px; font-weight: 600; color:#0f172a;
  display: flex; gap: 8px; align-items: center;
}
.sidebar-header .actions { display: flex; gap: 8px; }

.btn {
  padding: 6px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: #fff;
  cursor: pointer;
  font-size: 12px;
  color:#0f172a;
  transition:.15s;
}
.btn:hover{ background:var(--blue-50) }
.btn.primary{
  background:var(--blue-600); color:#fff; border-color:transparent;
  box-shadow: 0 6px 14px rgba(26,117,255,.18);
}

.exp-search { padding: 10px 12px; border-bottom:1px solid var(--border); background:#fff; }
.exp-search input {
  width:100%; padding:10px 12px;
  border:1px solid var(--border); border-radius:10px; outline:none;
  background: var(--blue-50);
}

.exp-list{ padding:10px 8px 16px; overflow:auto; }
.exp-group{ margin-top:10px; }
.group-title{
  padding:8px 10px; font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:.06em;
}
.exp-item {
  margin:6px 6px;
  padding:10px 12px;
  background:#fff;
  border:1px solid var(--border);
  border-radius:10px;
  cursor:pointer;
  transition:.15s;
  display:flex;
  flex-direction:column;
  gap:6px;
}
.exp-item:hover{ background:var(--blue-50); }
.exp-item.active{
  border-color: var(--blue-400);
  box-shadow: 0 0 0 3px rgba(102,179,255,.25);
  background: #f8fbff;
}
.exp-name{ font-weight:600 }
.badges{ display:flex; gap:6px; align-items:center; flex-wrap:wrap; }
.badge {
  font-size:11px; padding:2px 8px; border-radius:999px; border:1px solid var(--border); background:#fff;
}
.badge.blue{ background: var(--blue-100); border-color: var(--blue-300); }
.badge.green{ background: #e8f7ef; border-color:#b7ebc6; }
.meta{ font-size:12px; color:var(--muted) }



/* --- 复用你原来的 sidebar 样式，这里只加 modal --- */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
}
.modal {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  width: 400px;
  max-width: 90%;
  box-shadow: 0 6px 20px rgba(0,0,0,.15);
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.modal h3 { margin: 0 0 6px; font-size: 16px; }
.form { display: flex; flex-direction: column; gap: 10px; }
.form label { font-size: 13px; font-weight: 500; color: #374151; }
.form input, .form textarea, .form select {
  padding: 8px 10px;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 13px;
  outline: none;
}
.modal-actions { display: flex; justify-content: flex-end; gap: 10px; }
</style>
