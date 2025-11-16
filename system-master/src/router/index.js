import { createRouter, createWebHistory } from 'vue-router';

// 导入页面组件（普通JS导入）
import HomePage from '../views/train/home.vue'; 

// 导入数据相关页面
import Method from '../views/dataset/Method.vue';
import Dataset from '../views/dataset/Dataset.vue';  
import DVersion from '../views/dataset/DVersion.vue';
import MVersion from '../views/dataset/MVersion.vue';
import Processed from '../views/dataset/Processed.vue';
import PVersion from '../views/dataset/PVersion.vue';
import DsRun from '../views/dataset/DsRun.vue';

// 导入算法相关页面
import AlgorithmManage from '../views/AlgorithmManage.vue';
import AlgorithmVersionDetail from '../views/AlgorithmVersionDetail.vue';
import AlgorithmVersionList from '../views/AlgorithmVersionList.vue';

// 导入模型相关页面
import ModelManage from '../views/models/ModelManage.vue';
import ModelVersionList from '../views/models/ModelVersionList.vue';
import ModelVersionDetail from '../views/models/ModelVersionDetail.vue';
import ModelVersionCompare from '../views/models/ModelVersionCompare.vue';


// 定义路由规则
const routes = [
  {
    path: '/',
    name: 'Home',
    component: HomePage // 直接导入
  },
  // 数据集相关路由
  {
    path: "/dataset",
    name: 'Dataset',
    component: Dataset
  },
  {
    path: "/dVersion",
    name: 'DVersion',
    component: DVersion
  },
  {
    path: "/method",
    name: 'Method',
    component: Method
  },
  {
    path: "/mVersion",
    name: 'MVersion',
    component: MVersion
  },
  {
    path: "/processed",
    name: 'Processed',
    component: Processed
  },
  {
    path: "/pVersion",
    name: 'PVersion',
    component: PVersion
  },
  {
    path: "/dsRun",
    name: 'DsRun',
    component: DsRun
  },
  // 算法相关路由
  {
    path: "/algorithm",
    name: 'Algorithm',
    component: AlgorithmManage
  },
  {
    path: "/algorithms/:id",
    name: 'AlgorithmDetail',
    component: AlgorithmVersionDetail
  },
  {
    path: "/algorithms/:id/versions",
    name: 'AlgorithmVersions',
    component: AlgorithmVersionList
  },
  {
    path: "/algorithms/:id/versions/:versionId",
    name: 'AlgorithmVersionDetail',
    component: AlgorithmVersionDetail
  },
  // 模型相关路由
  {
    path: "/model",
    name: 'Model',
    component: ModelManage
  },
  {
    path: "/models/:id",
    name: 'ModelDetail',
    component: ModelVersionList
  },
  {
    path: "/models/:id/versions",
    name: 'ModelVersions',
    component: ModelVersionList
  },
  {
    path: "/models/:id/versions/:versionId",
    name: 'ModelVersionDetail',
    component: ModelVersionDetail
  },
  {
    path: "/models/:id/versions/compare",
    name: 'ModelVersionCompare',
    component: ModelVersionCompare
  },
  {
    path: "/experiments",
    name: "Experiments",
    component: () => import("../views/trainprocess/Experimentlist.vue"),
  },
  {
    path: "/experiments/:experimentId/versions",
    name: "ExperimentVersions",
    component: () => import("../views/trainprocess/ExperimentVersions.vue"),
  },
  {
    path: "/experiments/:experimentId/versions/:versionId",
    name: "VersionDetail",
    component: () => import("../views/trainprocess/testpipeline.vue"),
  },
  {
    path: "/testScript",
    name: "Pipeline",
    component: () => import("../views/trainprocess/pythonScipt.vue"),
  },
];

// 创建路由实例（关键！）
const router = createRouter({
  history: createWebHistory(), // 使用History模式
  routes // 挂载路由配置
});

export default router; // 导出实例