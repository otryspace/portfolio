<script setup>
import { Book, ArrowUpRight, Star, GitFork, CircleDot } from '@lucide/vue'
import { computed } from 'vue'
import { langColor } from '../langColors.js'

const props = defineProps({
  repo: Object,
})

const color = computed(() => (props.repo.language ? langColor(props.repo.language) : ''))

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
  <a class="repo-card" :href="repo.html_url" target="_blank" rel="noopener">
    <h3><Book />{{ repo.name }}<small v-if="repo.fork">Fork</small><ArrowUpRight /></h3>
    <p>{{ repo.description || '暂无描述' }}</p>
    <div v-if="repo.topics?.length" class="topics">
      <span v-for="t in repo.topics.slice(0, 4)" :key="t">{{ t }}</span>
    </div>
    <div class="meta">
      <span v-if="repo.language"><i class="dot" :style="{ background: color }"></i>{{ repo.language }}</span>
      <span title="Stars"><Star />{{ repo.stargazers_count }}</span>
      <span title="Forks"><GitFork />{{ repo.forks_count }}</span>
      <span v-if="repo.open_issues_count" title="Issues"><CircleDot />{{ repo.open_issues_count }}</span>
      <time>{{ timeAgo }}更新</time>
    </div>
  </a>
</template>
