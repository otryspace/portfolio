<script setup>
import { computed } from 'vue'
import { langColor } from '../langColors.js'

const props = defineProps({
  repo: Object,
  index: { type: Number, default: 0 },
})

const color = computed(() => (props.repo.language ? langColor(props.repo.language) : ''))
const no = computed(() => String(props.index + 1).padStart(2, '0'))

const timeAgo = computed(() => {
  const d = new Date(props.repo.pushed_at)
  const diff = (Date.now() - d.getTime()) / 1000
  if (diff < 3600) return `${Math.max(1, Math.floor(diff / 60))} 分钟前`
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`
  if (diff < 86400 * 30) return `${Math.floor(diff / 86400)} 天前`
  if (diff < 86400 * 365) return `${Math.floor(diff / (86400 * 30))} 个月前`
  return `${Math.floor(diff / (86400 * 365))} 年前`
})
</script>

<template>
  <a
    class="repo-card"
    :href="repo.html_url"
    target="_blank"
    rel="noopener"
    :style="{ '--lang-color': color || 'var(--border-strong)' }"
  >
    <span class="rc-langline"></span>
    <div class="rc-top">
      <span class="rc-no">{{ no }}</span>
      <span v-if="repo.fork" class="badge">fork</span>
      <span class="rc-arrow">↗</span>
    </div>
    <h3 class="name">{{ repo.name }}</h3>
    <p class="desc">{{ repo.description || '暂无描述' }}</p>
    <div class="badges">
      <span v-if="repo.language" class="badge">
        <span class="dot" :style="{ background: color }"></span>{{ repo.language }}
      </span>
      <span v-for="t in (repo.topics || []).slice(0, 2)" :key="t" class="badge"># {{ t }}</span>
    </div>
    <div class="meta">
      <span class="item" title="stars">
        <span class="star-icon">★</span> <b>{{ repo.stargazers_count }}</b>
      </span>
      <span class="item" title="forks">⑃ <b>{{ repo.forks_count }}</b></span>
      <span v-if="repo.open_issues_count" class="item" title="open issues">
        ◉ <b>{{ repo.open_issues_count }}</b>
      </span>
      <span class="time">{{ timeAgo }}</span>
    </div>
  </a>
</template>