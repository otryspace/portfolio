<script setup>
import { computed } from 'vue'

const props = defineProps({
  events: { type: Array, default: () => [] },
  loading: Boolean,
  username: String,
})

const ICONS = {
  WatchEvent: '★',
  ForkEvent: '⑃',
  PushEvent: '↑',
  CreateEvent: '✦',
  DeleteEvent: '✕',
  IssuesEvent: '◉',
  IssueCommentEvent: '❝',
  PullRequestEvent: '⇄',
  PullRequestReviewEvent: '✓',
  ReleaseEvent: '⬡',
  CommitCommentEvent: '❞',
  MemberEvent: '❋',
  PublicEvent: '◍',
}

const VERBS = {
  WatchEvent: (e) => `starred <b>${e.repo.name}</b>`,
  ForkEvent: (e) => `forked <b>${e.repo.name}</b>`,
  PushEvent: (e) => {
    const n = e.payload?.size || e.payload?.commits?.length || 1
    const branch = e.payload?.ref?.replace('refs/heads/', '') || ''
    return `pushed <b>${n}</b> commit${n > 1 ? 's' : ''} to <b>${e.repo.name}</b>${branch ? ` <i>@${branch}</i>` : ''}`
  },
  CreateEvent: (e) => {
    const t = e.payload?.ref_type
    if (t === 'branch') return `created branch <b>${e.payload.ref}</b> in <b>${e.repo.name}</b>`
    if (t === 'repository') return `created repository <b>${e.repo.name}</b>`
    return `created <b>${e.payload.ref_type}</b> in <b>${e.repo.name}</b>`
  },
  DeleteEvent: (e) => `deleted ${e.payload?.ref_type || ''} in <b>${e.repo.name}</b>`,
  IssuesEvent: (e) => {
    const a = e.payload?.action
    const issue = e.payload?.issue
    const verb = a === 'opened' ? 'opened' : a === 'closed' ? 'closed' : a === 'reopened' ? 'reopened' : a
    return `${verb} issue <b>#${issue?.number}</b> in <b>${e.repo.name}</b>`
  },
  IssueCommentEvent: (e) => `commented on <b>#${e.payload?.issue?.number}</b> in <b>${e.repo.name}</b>`,
  PullRequestEvent: (e) => {
    const a = e.payload?.action
    const verb = a === 'opened' ? 'opened' : a === 'closed' ? 'closed' : a === 'merged' ? 'merged' : a
    return `${verb} PR <b>#${e.payload?.pull_request?.number}</b> in <b>${e.repo.name}</b>`
  },
  PullRequestReviewEvent: (e) => `reviewed PR <b>#${e.payload?.pull_request?.number}</b> in <b>${e.repo.name}</b>`,
  ReleaseEvent: (e) =>
    `${e.payload?.action === 'published' ? 'published' : e.payload?.action} release <b>${e.payload?.release?.tag_name}</b> in <b>${e.repo.name}</b>`,
  CommitCommentEvent: (e) => `commented on a commit in <b>${e.repo.name}</b>`,
  MemberEvent: (e) => `${e.payload?.action} member in <b>${e.repo.name}</b>`,
  PublicEvent: (e) => `made <b>${e.repo.name}</b> public`,
}

function fmtDate(iso) {
  const d = new Date(iso)
  const diff = (Date.now() - d.getTime()) / 1000
  if (diff < 3600) return `${Math.max(1, Math.floor(diff / 60))}m ago`
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
  if (diff < 86400 * 30) return `${Math.floor(diff / 86400)}d ago`
  return d.toISOString().slice(0, 10)
}

// 同仓库同类型的连续事件合并（如 "pushed 12 commits"），其余去重
const rows = computed(() => {
  const seen = new Set()
  const out = []
  for (const e of props.events) {
    if (!VERBS[e.type]) continue
    const key = `${e.type}:${e.repo.name}`
    const prev = out[out.length - 1]
    // 连续同类 push：累计 commit 数
    if (
      prev && prev.type === 'PushEvent' && e.type === 'PushEvent' &&
      prev.repo.name === e.repo.name
    ) {
      prev.count += e.payload?.size || 1
      prev.latest = e.created_at
      continue
    }
    if (seen.has(key)) continue
    seen.add(key)
    out.push({
      type: e.type,
      repo: e.repo,
      event: e,
      created_at: e.created_at,
      count: e.type === 'PushEvent' ? (e.payload?.size || 1) : 0,
      latest: e.created_at,
    })
    if (out.length >= 12) break
  }
  return out
})

function pushText(row) {
  const n = row.count
  const branch = row.event.payload?.ref?.replace('refs/heads/', '') || ''
  return `pushed <b>${n}</b> commit${n > 1 ? 's' : ''} to <b>${row.repo.name}</b>${branch ? ` <i>@${branch}</i>` : ''}`
}
</script>

<template>
  <div v-if="loading" class="activity-empty">
    <span class="dim">$ fetching events…</span>
  </div>

  <div v-else-if="!rows.length" class="activity-empty">
    <div class="glyph">$ git log --author={{ username }}</div>
    <p class="dim">最近 90 天没有公开活动 —— push 一个 commit 试试。</p>
  </div>

  <ol v-else class="timeline">
    <li v-for="(row, i) in rows" :key="i" class="trow">
      <span class="tdot" :class="'t-' + row.type"></span>
      <span class="tglyph">{{ ICONS[row.type] || '·' }}</span>
      <span class="tbody" v-html="row.type === 'PushEvent' ? pushText(row) : VERBS[row.type](row.event)"></span>
      <span class="tdate">{{ fmtDate(row.type === 'PushEvent' ? row.latest : row.created_at) }}</span>
    </li>
  </ol>
</template>