<script setup>
import { ref, computed, watch } from 'vue'
import { Star, GitFork, GitCommitHorizontal, Plus, Trash2, CircleDot, MessageSquare, GitPullRequest, Tag, Users, Globe } from '@lucide/vue'

const props = defineProps({ events: { type: Array, default: () => [] } })
const expanded = ref(false)
watch(() => props.events, () => { expanded.value = false })

const actions = {
  WatchEvent: [Star, '收藏了仓库'],
  ForkEvent: [GitFork, '派生了仓库'],
  PushEvent: [GitCommitHorizontal, '推送了代码'],
  CreateEvent: [Plus, '创建了资源'],
  DeleteEvent: [Trash2, '删除了分支或标签'],
  IssuesEvent: [CircleDot, '更新了 Issue'],
  IssueCommentEvent: [MessageSquare, '发表了评论'],
  PullRequestEvent: [GitPullRequest, '更新了拉取请求'],
  PullRequestReviewEvent: [GitPullRequest, '审查了代码'],
  ReleaseEvent: [Tag, '更新了版本'],
  CommitCommentEvent: [MessageSquare, '评论了提交'],
  MemberEvent: [Users, '更新了协作者'],
  PublicEvent: [Globe, '公开了仓库'],
}

const rows = computed(() => props.events.filter(e => actions[e.type] && e.repo?.name).map(e => {
  const [icon, label] = actions[e.type]
  const type = { repository: '仓库', branch: '分支', tag: '标签' }[e.payload?.ref_type]
  const text = e.type === 'CreateEvent' && type ? '创建了' + type : label
  const date = new Date(e.created_at)
  return {
    icon, text, name: e.repo.name, id: e.id,
    date: date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' }),
    time: date.toLocaleString('zh-CN'),
  }
}))
</script>

<template>
  <div v-if="!rows.length" class="activity-empty dim">暂无公开动态</div>
  <template v-else>
    <ol class="timeline">
      <li v-for="row in rows.slice(0, expanded ? rows.length : 4)" :key="row.id" class="trow">
        <component :is="row.icon" />
        <a class="tbody" :href="'https://github.com/' + row.name" target="_blank" rel="noopener">
          {{ row.text }}<b>{{ row.name }}</b>
        </a>
        <time class="tdate" :title="row.time">{{ row.date }}</time>
      </li>
    </ol>
    <button v-if="rows.length > 4" class="more" @click="expanded = !expanded">
      {{ expanded ? '收起动态' : '查看更多动态' }}
    </button>
  </template>
</template>
