// store/index.js
import { createStore } from "vuex";

export default createStore({
  state: {
    selectedExperiment: null,  // 当前选中实验及版本信息
    versionInfo: null          // 新建版本返回的数据
  },
  mutations: {
    setSelectedExperiment(state, payload) {
      state.selectedExperiment = payload;
    },
    setVersionInfo(state, payload) {
      state.versionInfo = payload;
    },
  },
  actions: {
    updateSelectedExperiment({ commit }, payload) {
      commit("setSelectedExperiment", payload);
    },
    updateVersionInfo({ commit }, payload) {
      commit("setVersionInfo", payload);
    },
  },
  getters: {
    getSelectedExperiment: (state) => state.selectedExperiment,
    getVersionInfo: (state) => state.versionInfo,
  },
});
