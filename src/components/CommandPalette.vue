<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { DEFAULT_USERNAME } from '../config.js'

const props = defineProps({
  open: Boolean,
  loading: Boolean,
  username: String,
})
const emit = defineEmits(['close', 'goto', 'toggle-theme', 'refresh', 'open-token', 'apply-user'])

const query = ref('')
const sel = ref(0)
const input = ref(null)

const commands = computed(() => {
  const base = [
    { id: 'top', label: '跳转到 首页', hint: '跳转', run: () => emit('goto', 'top') },
    { id: 'projects', label: '跳转到 项目', hint: '跳转', run: () => emit('goto', 'projects') },
    { id: 'activity', label: '跳转到 动态', hint: '跳转', run: () => emit('goto', 'activity') },
    { id: 'theme', label: '切换 暗色 / 亮色 主题', hint: '外观', run: () => emit('toggle-theme') },
    { id: 'refresh', label: '刷新 GitHub 数据', hint: '数据', run: () => emit('refresh') },
    { id: 'token', label: '设置 GitHub Token', hint: '数据', run: () => emit('open-token') },
  ]
  if (props.username !== DEFAULT_USERNAME && !props.loading) {
    base.unshift({ id: 'home', label: '返回 @' + DEFAULT_USERNAME, hint: '主页', run: () => emit('apply-user', DEFAULT_USERNAME) })
  }
  const q = query.value.trim().toLowerCase()
  if (!q) return base
  const matches = base.filter(c => c.label.toLowerCase().includes(q))
  const name = q.replace(/^u\s+|^@/, '')
  if (!props.loading && /^[a-z0-9-]{1,39}$/.test(name)) {
    matches.push({ id: 'user', label: '查看 @' + name, hint: 'GitHub 用户', run: () => emit('apply-user', name) })
  }
  return matches
})

watch(
  () => props.open,
  async (v) => {
    if (v) {
      query.value = ''
      sel.value = 0
      await nextTick()
      input.value?.focus()
    }
  }
)

watch(query, () => (sel.value = 0))

function run(i) {
  const c = commands.value[i]
  if (!c) return
  c.run()
  emit('close')
}

function onKey(e) {
  if (e.isComposing) return
  if (e.key === 'Escape') emit('close')
  else if (e.key === 'ArrowDown') { sel.value = Math.max(0, Math.min(sel.value + 1, commands.value.length - 1)); e.preventDefault() }
  else if (e.key === 'ArrowUp') { sel.value = Math.max(sel.value - 1, 0); e.preventDefault() }
  else if (e.key === 'Enter') run(sel.value)
}
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="palette-backdrop" @click.self="emit('close')">
      <div class="palette" @keydown="onKey">
        <div class="palette-input-row">
          <span class="palette-prompt">❯</span>
          <input
            ref="input"
            v-model="query"
            class="palette-input"
            placeholder="输入 GitHub 用户名或命令"
            spellcheck="false"
          />
          <kbd class="palette-kbd">esc</kbd>
        </div>
        <ul class="palette-list">
          <li
            v-for="(c, i) in commands"
            :key="c.id"
            class="palette-item"
            :class="{ sel: i === sel }"
            @mouseenter="sel = i"
            @click="run(i)"
          >
            <span class="palette-item-label">{{ c.label }}</span>
            <span class="palette-item-hint">{{ c.hint }}</span>
          </li>
          <li v-if="!commands.length" class="palette-empty">没有匹配的命令或有效用户名</li>
        </ul>
        <div class="palette-foot">
          <span><kbd>↑↓</kbd> 选择</span>
          <span><kbd>enter</kbd> 执行</span>
          <span class="dim">当前 @{{ username }}</span>
        </div>
      </div>
    </div>
  </Teleport>
</template>