<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import { SITE } from '../config.js'

const props = defineProps({
  open: Boolean,
  username: String,
})
const emit = defineEmits(['close', 'goto', 'toggle-theme', 'refresh', 'open-token', 'apply-user'])

const query = ref('')
const sel = ref(0)
const input = ref(null)

const commands = computed(() => {
  const base = [
    { id: 'top', label: '跳转到 首页', hint: 'goto', run: () => emit('goto', 'top') },
    { id: 'projects', label: '跳转到 项目', hint: 'goto', run: () => emit('goto', 'projects') },
    { id: 'activity', label: '跳转到 动态', hint: 'goto', run: () => emit('goto', 'activity') },
    { id: 'theme', label: '切换 暗色 / 亮色 主题', hint: 'view', run: () => emit('toggle-theme') },
    { id: 'refresh', label: '刷新 GitHub 数据', hint: 'data', run: () => emit('refresh') },
    { id: 'token', label: '设置 GitHub Token', hint: 'data', run: () => emit('open-token') },
  ]
  // 输入 u xxx → 切换用户
  const m = query.value.trim().match(/^u\s+(\S+)/i)
  if (m) {
    base.unshift({
      id: 'user',
      label: `查看 @${m[1]} 的数据`,
      hint: 'user',
      run: () => emit('apply-user', m[1]),
    })
  }
  const q = query.value.trim().toLowerCase()
  if (!q || q.startsWith('u ')) return base
  return base.filter((c) => c.label.toLowerCase().includes(q))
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
  if (e.key === 'Escape') emit('close')
  else if (e.key === 'ArrowDown') { sel.value = Math.min(sel.value + 1, commands.value.length - 1); e.preventDefault() }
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
            placeholder="输入命令…  u 用户名 可切换用户"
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
          <li v-if="!commands.length" class="palette-empty">no matches</li>
        </ul>
        <div class="palette-foot">
          <span><kbd>↑↓</kbd> 选择</span>
          <span><kbd>enter</kbd> 执行</span>
          <span class="dim">gh_dashboard · {{ SITE.name }}</span>
        </div>
      </div>
    </div>
  </Teleport>
</template>