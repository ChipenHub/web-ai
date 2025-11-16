<template>
  <div class="versions-page">
    <!-- 顶部黑色菜单栏 -->
    <TopNav />

    <!-- 主体内容 -->
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <!-- 面包屑 -->
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/experiments' }">实验</el-breadcrumb-item>
          <el-breadcrumb-item>{{ experimentname }}</el-breadcrumb-item>
          <el-breadcrumb-item>版本管理</el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 卡片头部标题 -->
        <div class="header-box">
          <span class="title">版本管理</span>
        </div>

        <!-- 查询区 -->
        <div class="query-container">
          <el-form :inline="true" :model="queryForm" size="medium" class="query-form">
            <el-form-item label="版本名称">
              <el-input
                v-model="queryForm.version_name"
                placeholder="请输入版本名称"
                clearable
                style="width: 220px"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleQuery">查询</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 操作区 -->
        <div class="action-bar">
          <div class="action-buttons">
            <el-button type="primary" size="medium" @click="showCreateVer = true">+ 新建版本</el-button>
            <el-button size="medium" @click="fetchVersions">刷新</el-button>
          </div>
        </div>

        <!-- 版本表格 -->
        <el-table
          :data="filteredVersions"
          stripe
          style="width: 100%; margin-top: 16px"
          class="version-table"
        >
          <el-table-column prop="version_number" label="版本号" width="140" />
          <el-table-column prop="version_name" label="版本名称" width="160" />
          <el-table-column prop="description" label="版本描述" min-width="220" show-overflow-tooltip />
          <el-table-column prop="run_time" label="训练耗时" width="120" />
          <el-table-column prop="create_name" label="创建者" width="120" />
          <el-table-column prop="create_time" label="创建时间" width="180" />
          <el-table-column label="操作" width="200" align="left">
            <template #default="{ row }">
              <div class="operation-buttons">
                <el-button type="text" size="small" @click="viewVersion(row)">查看</el-button>
                <!-- <el-button type="text" size="small" @click="editVersion(row)">编辑</el-button>
                <el-button type="text" size="small" style="color: red" @click="deleteVersion(row)">删除</el-button> -->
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
            :page-sizes="[5, 10, 20, 50]"
            layout="total, sizes, prev, pager, next, jumper"
            background
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>

        <!-- ---------------- 分支关系和图谱 ---------------- -->
        <div class="branch-graph-section" style="margin-top: 24px;">
          <!-- 分支关系 -->
          <!-- <el-card shadow="never" style="margin-bottom: 20px;">
            <div class="panel-header">分支关系</div>
            <div class="git-graph">
              <pre v-for="(line, idx) in gitGraph" :key="idx" class="git-line">
{{ line }}
              </pre>
            </div>
          </el-card> -->

          <!-- 版本图谱 -->
          <el-button type="primary" @click="resetGraphView()" style="margin-top: 10px;">还原图谱</el-button>
          <el-card shadow="never">
            <div class="panel-header">版本图谱</div>
            <div class="graph-tools">
              <el-input v-model="searchNode" placeholder="搜索节点" size="small" />
            </div>
            <div id="versionGraphWrapper" class="graph-container" style="position: relative;">
              <div id="versionGraph" ref="graphRef" style="width:100%; height:500px;"></div>
              <div class="legend">
                <div><span class="legend-box exp"></span> 实验 (Experiment)</div>
                <div><span class="legend-box ver"></span> 版本 (Version)</div>
                <div><span class="legend-box algo"></span> 算法 (Algorithm)</div>
                <div><span class="legend-box data"></span> 数据集 (Dataset)</div>
                <div><span class="legend-box model"></span> 模型 (Model)</div>
              </div>
            </div>
          </el-card>
        </div>

      </el-card>
    </el-main>

    <!-- 新建版本弹窗 -->
    <el-dialog v-model="showCreateVer" title="新建版本" width="600px">
      <el-divider style="margin-top: 5px; padding-top: 10px;" />
      <el-form 
        :model="newVersion" 
        label-width="120px" 
        style="margin: 0 auto; width: 80%"
      >
        <el-form-item label="所属实验">
          <el-input v-model="experimentname" disabled />
        </el-form-item>
        <el-form-item label="父版本号">
          <el-select v-model="newVersion.parent" placeholder="请选择父版本">
            <el-option
              v-for="ver in versions"
              :key="ver.id"
              :label="ver.version_number"
              :value="{ id: ver.id, version: ver.version }"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="版本名称">
          <el-input v-model="newVersion.version_name" placeholder="请输入版本名称" />
        </el-form-item>
        <el-form-item label="版本描述">
          <el-input v-model="newVersion.description" type="textarea" placeholder="请输入版本描述" />
        </el-form-item>
        <el-form-item label="归属类型" prop="type">
          <el-input v-model="newVersion.owner_type" placeholder="请输入归属类型" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCreateVer = false">取消</el-button>
          <el-button type="primary" @click="createVersion">确认</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import api from "../../api";
import TopNav from "../../components/train/TopNav.vue";
import { DataSet, Network } from "vis-network/standalone";

const route = useRoute();
const router = useRouter();

const experimentid = route.params.experimentId;
const experimentname = route.query.experimentName;

const queryForm = reactive({ version_name: "" });
const pagination = reactive({ current: 1, pageSize: 5, total: 1 });
const versions = ref([]);
const showCreateVer = ref(false);

const newVersion = ref({
  parent: "",
  version_name: "",
  description: "",
  owner_type: ""
});

//分支关系 & 图谱
const gitGraph = ref([]);
const graphRef = ref(null);
const searchNode = ref("");

// 获取版本列表
const fetchVersions = async () => {
  try {
    const res = await api.get("/experiments/experiments/version/list", {
      params: { experiment_id: experimentid }
    });
    
    versions.value = res.data.versions.map(v => ({
      id: v.id,
      version_number: v.version_number,
      version_name: v.version_name,
      description: v.description,
      run_time: v.run_time,
      create_name: v.create_name || "admin",
      create_time: v.create_time
    }));
  } catch (err) {
    console.warn("接口失败，使用假数据", err);
    versions.value = [
      {
        id: "1",
        version_number: "v1.0",
        version_name: "初始版本",
        description: "这是第一个版本，包含基础训练逻辑。",
        run_time: "120s",
        create_name: "张三",
        create_time: "2025-09-01 12:30:00"
      },
      {
        id: "2",
        version_number: "v2.0",
        version_name: "优化数据处理",
        description: "改进了数据加载与预处理。",
        run_time: "125s",
        create_name: "王小明",
        create_time: "2025-09-02 15:00:00"
      },
      {
        id: "3",
        version_number: "v3.0",
        version_name: "改进模型结构",
        description: "模型结构升级，准确率提高。",
        run_time: "100s",
        create_name: "李华",
        create_time: "2025-09-03 10:00:00"
      }
    ];
    pagination.total = versions.value.length;
  } 
};

// 过滤
const filteredVersions = computed(() => {
  if (!queryForm.version_name) return versions.value;
  return versions.value.filter(v => v.version_name.includes(queryForm.version_name));
});

// 操作
const viewVersion = (ver) => {
  router.push({ 
    name: "VersionDetail", 
    params: { 
      experimentId: experimentid, 
      versionId: ver.id, 
    },
    query: { 
      source: "readonly" ,
      experimentName: experimentname,
      currentVersion: ver.version
    }
  });
};

// 新建版本
const createVersion = async () => {
  try {
    const parent = newVersion.value.parent; // { id: xxx, version: 'V1.0' } 或 null
    const parentId = parent ? parent.id : null;
    const parentVersion = parent ? parent.version : null;

    showCreateVer.value = false;
    // await fetchVersions();
    // 跳转到父版本详情
    router.push({
      name: "VersionDetail",
      params: { 
        experimentId: experimentid, 
        versionId: parentId || "root"
      },
      query: { 
        source: "editanle" ,
        experimentName: experimentname, 
        parentVersion: parentVersion,
        versionName: newVersion.value.version_name,
        description: newVersion.value.description,
        ownerType: newVersion.value.owner_type
      }
    });

    newVersion.value = { parent: "", version_name: "", description: "" , owner_type:""};

  } catch (err) {

    console.error(err);
  }
};

// 查询
const handleQuery = () => { pagination.current = 1; };
const handleReset = () => { queryForm.version_name = ""; pagination.current = 1; };

// 分页
const handleSizeChange = (val) => { pagination.pageSize = val; };
const handleCurrentChange = (val) => { pagination.current = val; };
// -------- 全局变量保存 DataSet --------
let nodesDS = null;
let edgesDS = null;
let network = null;

// 还原按钮的方法
const resetGraphView = () => {
  if (nodesDS && edgesDS) {
    nodesDS.forEach(n => nodesDS.update({ id: n.id, hidden: false }));
    edgesDS.forEach(e => edgesDS.update({ id: e.id, hidden: false }));
    if (network) {
      // 把画布也居中恢复
      network.fit({ animation: true });
    }
  }
};

const fetchGraph = async () => {
  try {
    const res = await api.get("/experiments/experiments/version/graph", { params: { experiment_id: experimentid } });
    let { nodes, edges } = res.data.graph;

    // 用 DataSet 管理，方便隐藏/恢复
    nodesDS = new DataSet(nodes);
    edgesDS = new DataSet(edges);

    const network = new Network(graphRef.value, { nodes: nodesDS, edges: edgesDS }, {
      physics: {
        stabilization: false,
        barnesHut: {
          gravitationalConstant: -8000,
          springLength: 460,
          springConstant: 0.008,
          damping: 0.09
        }
      },
      edges: {
        arrows: { to: { enabled: true, scaleFactor: 0.7 } },
        smooth: { type: "dynamic" },
        color: { color: "#999", highlight: "#333", hover: "#555" },
        width: 1,
        shadow: true
      },
      nodes: {
        shape: "dot",
        size: 28,
        borderWidth: 2,
        borderWidthSelected: 3,
        shadow: true,
        font: { size: 14, color: "#222", face: "Inter" }
      },
      groups: { 
        Experiment: { 
          color: { 
            background: "#3b82f6", border: "#1e40af", 
            highlight: { 
              background: "#60a5fa", 
              border: "#1d4ed8" 
            } 
          }, 
          shape: "dot", 
          size: 35, 
          font: { 
            color: "white", 
            size: 16, 
            bold: true 
          } 
        }, 
        Version: { 
          color: { 
            background: "#facc15", 
            border: "#b45309", 
            highlight: { 
              background: "#fde047", 
              border: "#92400e" 
            } 
          }, 
          shape: "dot", size: 28 
        }, 
        Algorithm: { 
          color: { 
            background: "#22c55e", 
            border: "#166534", 
            highlight: { 
              background: "#4ade80", 
              border: "#15803d" 
            } 
          }, 
          shape: "diamond", 
          size: 32 
        }, 
        Dataset: { 
          color: { 
            background: "#a855f7", 
            border: "#6b21a8", 
            highlight: { 
              background: "#c084fc", 
              border: "#7e22ce" 
            } 
          }, 
          shape: "hexagon", size: 32 
        }, 
        Model: { 
          color: { 
            background: "#ef4444", 
            border: "#991b1b", 
            highlight: { 
              background: "#f87171", 
              border: "#b91c1c" 
            } 
          }, 
          shape: "triangle", 
          size: 32 
        } 
      },
      interaction: {
        hover: true,
        tooltipDelay: 80,
        navigationButtons: true,
        keyboard: true,
        dragNodes: true,
        zoomView: true,
        hoverConnectedEdges: true,
        selectConnectedEdges: true
      }
    });

    // 点击节点：只显示自己和直接相邻的节点 & 边
    network.on("click", function (params) {
      if (params.nodes.length > 0) {
        const clickedNodeId = params.nodes[0];

        // 找出直接相邻的边
        const connectedEdges = edges.filter(e => e.from === clickedNodeId || e.to === clickedNodeId);
        const connectedNodes = new Set([clickedNodeId]);

        connectedEdges.forEach(e => {
          connectedNodes.add(e.from);
          connectedNodes.add(e.to);
        });

        // 更新隐藏状态（不改颜色）
        nodesDS.forEach(n => {
          nodesDS.update({ id: n.id, hidden: !connectedNodes.has(n.id) });
        });
        edgesDS.forEach(e => {
          const isConnected = connectedEdges.some(ce => ce.id === e.id || (ce.from === e.from && ce.to === e.to));
          edgesDS.update({ id: e.id, hidden: !isConnected });
        });
      }
    });

  } catch (err) {
    console.error("获取版本图谱失败:", err);
  }
};




onMounted(() => {
  fetchVersions();
  fetchGraph();
});
</script>

<style scoped>
.versions-page { background-color: #f5f7fa; min-height: 100vh; }
.main-container { padding: 20px; }
.main-card { border-radius: 8px; overflow: hidden; box-shadow: 0 2px 12px rgba(0,0,0,0.05); }

.breadcrumb { padding: 10px 20px; border-bottom: 1px solid #f0f0f0; }
.header-box { padding: 16px 20px; border-bottom: 1px solid #f0f0f0; }
.title { font-size: 18px; font-weight: 600; color: #333; }
.query-container { padding: 20px; background-color: #fff; border-bottom: 1px solid #f0f0f0; }
.query-form { display: flex; align-items: center; }

.action-bar { padding: 16px 20px; background-color: #fff; border-bottom: 1px solid #f0f0f0; }
.action-buttons { display: flex; justify-content: flex-end; gap: 8px; }
.version-table { margin: 0; border-bottom: 1px solid #f0f0f0; }
.operation-buttons { display: flex; margin-left: -10px; }
.pagination-container { padding: 16px 20px; display: flex; justify-content: flex-end; }

.branch-graph-section { margin-top: 24px; }
.git-graph { background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; padding: 10px; font-family: monospace; font-size: 13px; white-space: pre; overflow-x: auto; }
.git-line { margin: 0; cursor: pointer; }
.git-line:hover { background: #f0f5ff; }

.graph-container { width: 100%; height: 500px; background: #f6fbff; border:1px dashed #e5e7eb; border-radius: 12px; margin:16px 0; position: relative; /* 新增 */;}
.legend {
  position: absolute;
  top: 12px;
  right: 12px;
  background: rgba(255,255,255,0.9);
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 12px;
  line-height: 20px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.1);
  z-index: 10;
}
.legend div {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
}
.legend-box.exp {
  background: #3b82f6;   /* Experiment 蓝色 */
  border-radius: 50%;     /* 圆形 */
  width: 20px;
  height: 20px;
}

.legend-box.ver {
  background: #facc15;   /* Version 黄色 */
  border-radius: 50%;     /* 圆形 */
  width: 16px;
  height: 16px;
}

.legend-box.algo {
  background: #22c55e;   /* Algorithm 绿色 */
  width: 16px;
  height: 16px;
  transform: rotate(45deg); /* 菱形 */
  display: inline-block;
}

.legend-box.data {
  background: #a855f7;   /* Dataset 紫色 */
  width: 16px;
  height: 16px;
  clip-path: polygon(25% 0%, 75% 0%, 100% 50%, 75% 100%, 25% 100%, 0% 50%); /* 六边形 */
}

.legend-box.model {
  background: #ef4444;   /* Model 红色 */
  width: 16px;
  height: 16px;
  clip-path: polygon(50% 0%, 0 100%, 100% 100%); /* 三角形 */
}


</style>
