<script setup>
import { computed } from 'vue'

const props = defineProps({
  events: { type: Array, default: () => [] },
})

// 90 天热力图：按事件日期计数（13 周 × 7 天，列=周）
const DAYS = 91

const cells = computed(() => {
  const counts = new Map()
  for (const e of props.events) {
    const d = String(e.created_at || '').slice(0, 10)
    if (d) counts.set(d, (counts.get(d) || 0) + 1)
  }
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  // 起点对齐到周日，保证 13 整列
  const start = new Date(today)
  start.setDate(start.getDate() - (DAYS - 1) - start.getDay())
  const out = []
  for (let i = 0; i < DAYS + start.getDay(); i++) {
    const d = new Date(start)
    d.setDate(start.getDate() + i)
    const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
    const n = counts.get(key) || 0
    const level = n === 0 ? 0 : n < 3 ? 1 : n < 8 ? 2 : n < 15 ? 3 : 4
    out.push({ key, n, level, future: d > today })
  }
  return out
})

function bg(level, future) {
  if (future) return 'transparent'
  if (level === 0) return 'var(--hm-0)'
  return `color-mix(in srgb, var(--accent) ${[0, 28, 50, 72, 95][level]}%, var(--card))`
}

const total = computed(() => props.events.length)
</script>

<template>
  <div class="heatmap-card">
    <div class="heatmap-head">
      <span class="heatmap-title">$ activity --heatmap</span>
      <span class="heatmap-total">{{ total }} events / 90d</span>
    </div>
    <div class="heatmap-grid" role="img" aria-label="最近 90 天活动热力图">
      <span
        v-for="c in cells"
        :key="c.key"
        class="hm-cell"
        :class="{ 'is-future': c.future }"
        :style="{ background: bg(c.level, c.future) }"
        :title="c.future ? '' : `${c.key} · ${c.n} events`"
      ></span>
    </div>
    <div class="heatmap-legend">
      <span class="dim">less</span>
      <span v-for="lv in [0, 1, 2, 3, 4]" :key="lv" class="hm-cell lg"
        :style="{ background: bg(lv, false) }"></span>
      <span class="dim">more</span>
    </div>
  </div>
</template>