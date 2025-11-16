<template>
  <div class="code-editor-wrapper">
    <!-- 只读模式 -->
    <pre v-if="!editable" class="readonly">
<code :class="`language-${language}`" ref="codeEl" v-html="highlightedCode"></code>
    </pre>

    <!-- 编辑模式 -->
    <div v-else class="editor-wrapper" ref="editorWrapper">
      <!-- 高亮层 -->
      <pre class="highlight" ref="highlightEl">
<code :class="`language-${language}`" v-html="highlightedInner"></code>
      </pre>
      <!-- 输入层 -->
      <div
        class="editor-input"
        contenteditable="true"
        ref="inputEl"
        @input="onInput"
        @scroll="syncScroll"
        spellcheck="false"
      ></div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, computed, onMounted, nextTick } from 'vue'
import Prism from 'prismjs'
import 'prismjs/components/prism-python.js'
import 'prismjs/components/prism-yaml.js'

const props = defineProps({
  code: { type: String, required: true },
  language: { type: String, default: 'yaml' },
  editable: { type: Boolean, default: false }
})
const emit = defineEmits(['update:code'])

const codeEl = ref(null)
const highlightEl = ref(null)
const inputEl = ref(null)
const editorWrapper = ref(null)

const innerCode = ref(props.code)

// 双向绑定
watch(innerCode, val => emit('update:code', val))
watch(() => props.code, async val => {
  if (val !== innerCode.value) innerCode.value = val
  await nextTick()
  if (!props.editable && codeEl.value) Prism.highlightElement(codeEl.value)
  if (props.editable && inputEl.value) inputEl.value.innerText = innerCode.value
})

const highlightedCode = computed(() => {
  return Prism.languages[props.language]
    ? Prism.highlight(props.code, Prism.languages[props.language], props.language)
    : props.code
})

const highlightedInner = computed(() => {
  return Prism.languages[props.language]
    ? Prism.highlight(innerCode.value, Prism.languages[props.language], props.language)
    : innerCode.value
})

// 初始化编辑器内容
onMounted(() => {
  if (props.editable && inputEl.value) inputEl.value.innerText = innerCode.value
})

// 输入事件
function onInput(e) {
  innerCode.value = e.target.innerText
}

// 滚动同步
function syncScroll() {
  if (inputEl.value && highlightEl.value) {
    highlightEl.value.scrollTop = inputEl.value.scrollTop
    highlightEl.value.scrollLeft = inputEl.value.scrollLeft
  }
}
</script>

<style scoped>
.code-editor-wrapper {
  height: 100%;
  width: 100%;
  min-height: 150px;
  font-family: 'Fira Code', monospace;
  font-size: 14px;
  line-height: 1.5;
}

/* 只读模式 */
.readonly {
  height: 100%;
  background: #2d2d2d;
  color: #f8f8f2;
  padding: 12px;
  border-radius: 6px;
  overflow: auto;
  white-space: pre;
}

/* 编辑模式容器 */
.editor-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 150px;
  background: #2d2d2d;
  border-radius: 6px;
  overflow: hidden;
}

/* 高亮层 */
.highlight {
  position: absolute;
  top: 0;
  left: 0;
  padding: 12px;
  margin: 0;
  color: #f8f8f2;
  pointer-events: none;
  white-space: pre-wrap;
  word-break: break-word;
  width: 100%;
  height: 100%;
  overflow: auto;
}

/* 输入层 (contenteditable) */
.editor-input {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  padding: 12px;
  margin: 0;
  font-family: 'Fira Code', monospace;
  font-size: 14px;
  line-height: 1.5;
  color: transparent; /* 隐藏文字 */
  caret-color: #f8f8f2;
  white-space: pre-wrap;
  word-break: break-word;
  overflow: auto;
  outline: none;
}
</style>
