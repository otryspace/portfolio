<script setup>
import { computed } from 'vue'

const props = defineProps({
  events: { type: Array, default: () => [] },
})

function dayKey(d) {
  return [d.getFullYear(), String(d.getMonth() + 1).padStart(2, '0'), String(d.getDate()).padStart(2, '0')].join('-')
}

const cells = computed(() => {
  const counts = new Map()
  for (const e of props.events) {
    const key = dayKey(new Date(e.created_at))
    counts.set(key, (counts.get(key) || 0) + 1)
  }
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const first = new Date(today)
  first.setDate(first.getDate() - 89)
  const start = new Date(first)
  start.setDate(first.getDate() - first.getDay())
  const out = []
  for (let i = 0; i < Math.ceil((90 + first.getDay()) / 7) * 7; i++) {
    const d = new Date(start)
    d.setDate(start.getDate() + i)
    const key = dayKey(d)
    const n = d < first ? 0 : counts.get(key) || 0
    const level = n === 0 ? 0 : n < 3 ? 1 : n < 8 ? 2 : n < 15 ? 3 : 4
    out.push({ key, n, level, outside: d > today || d < first })
  }
  return out
})

function bg(level, outside) {
  if (outside) return 'transparent'
  if (level === 0) return 'var(--hm-0)'
  return `color-mix(in srgb, var(--accent) ${[0, 28, 50, 72, 95][level]}%, var(--card))`
}

const total = computed(() => cells.value.reduce((sum, c) => sum + c.n, 0))
</script>

<template>
  <div class="heatmap-card">
    <div class="heatmap-head">
      <span class="heatmap-title">最近 90 天</span>
      <span class="heatmap-total">{{ total }} 次公开活动</span>
    </div>
    <div class="heatmap-grid" role="img" aria-label="最近 90 天活动热力图">
      <span
        v-for="c in cells"
        :key="c.key"
        class="hm-cell"
        :class="{ 'is-outside': c.outside }"
        :style="{ background: bg(c.level, c.outside) }"
        :title="c.outside ? '' : `${c.key} · ${c.n} events`"
      ></span>
    </div>
    <div class="heatmap-legend">
      <span class="dim">少</span>
      <span v-for="lv in [0, 1, 2, 3, 4]" :key="lv" class="hm-cell lg"
        :style="{ background: bg(lv, false) }"></span>
      <span class="dim">多</span>
    </div>
  </div>
</template>