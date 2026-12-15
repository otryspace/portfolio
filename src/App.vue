<script setup>
import { BookMarked, Star, GitFork, Users, Search, Activity, ArrowUpRight, CalendarDays, MapPin, Building, Link } from '@lucide/vue'
import snapshot from './publicSnapshot.json'
import Landscape from './components/Landscape.vue'
import { ref, computed, onMounted, watch } from 'vue'
import RepoCard from './components/RepoCard.vue'
import ActivityFeed from './components/ActivityFeed.vue'
import ActivityHeatmap from './components/ActivityHeatmap.vue'
import CommandPalette from './components/CommandPalette.vue'
import SiteNav from './components/SiteNav.vue'
import SiteFooter from './components/SiteFooter.vue'
import { langColor } from './langColors.js'
import { DEFAULT_USERNAME, API_BASE, CACHE_MS, SITE } from './config.js'

/* ---------- 状态 ---------- */
const theme = ref(localStorage.getItem('gh-theme') || 'light')
const username = ref(localStorage.getItem('gh-user') || DEFAULT_USERNAME)
const profile = ref(null)
const repos = ref([])
const events = ref([])
const activityUnavailable = ref(false)
const loading = ref(false)
const error = ref('')
const search = ref('')
const sortBy = ref('updated') // stars | forks | updated | name
const langFilter = ref('all')
const pageSize = 8
const limit = ref(pageSize)
watch([search, langFilter, sortBy, username], () => { limit.value = pageSize })

watch(theme, (t) => {
  document.documentElement.setAttribute('data-theme', t)
  localStorage.setItem('gh-theme', t)
})

/* ---------- 数据获取 ---------- */
const cacheKey = (u) => `gh-cache:${u}`

// GitHub token（可选）：存在浏览器 localStorage，限额 60 → 5000 次/小时
const token = ref(localStorage.getItem('gh-token') || '')
const tokenInput = ref(token.value)
const showTokenBox = ref(false)

function applyToken() {
  if (loading.value) return
  saveToken(tokenInput.value)
  showTokenBox.value = false
  loadData(username.value, true)
}

function saveToken(t) {
  token.value = t.trim()
  if (token.value) localStorage.setItem('gh-token', token.value)
  else localStorage.removeItem('gh-token')
}

function readCache(u, allowStale = false) {
  try {
    const raw = localStorage.getItem(cacheKey(u))
    if (!raw) return null
    const data = JSON.parse(raw)
    if (!allowStale && Date.now() - data.ts > CACHE_MS) return null
    return data
  } catch { return null }
}

async function ghFetch(path) {
  const headers = { Accept: 'application/vnd.github+json' }
  if (token.value) headers.Authorization = `Bearer ${token.value}`
  const res = await fetch(API_BASE + path, { headers })
  if (!res.ok) throw new Error(`GitHub API 返回 ${res.status}`)
  return res.json()
}

async function loadData(u, force = false) {
  if (loading.value) return
  error.value = ''
  activityUnavailable.value = false
  if (profile.value && profile.value.login.toLowerCase() !== u.toLowerCase()) {
    profile.value = null
    repos.value = []
    events.value = []
  }
  if (!force) {
    const cached = readCache(u)
    if (cached) {
      localStorage.setItem('gh-user', u)
      profile.value = cached.profile
      repos.value = cached.repos
      events.value = cached.events || []
      loading.value = false
      return
    }
  }
  loading.value = true
  try {
    const enc = encodeURIComponent(u)
    const p = ghFetch(`/users/${enc}`)
    const r1 = ghFetch(`/users/${enc}/repos?per_page=100&page=1&sort=pushed`)
    const ev = ghFetch(`/users/${enc}/events/public?per_page=60`).catch(() => null)
    const [prof, firstPage, evts] = await Promise.all([p, r1, ev])
    let all = firstPage
    if (firstPage.length === 100) {
      const rest = await ghFetch(`/users/${enc}/repos?per_page=100&page=2&sort=pushed`)
      all = all.concat(rest)
    }
    profile.value = prof
    repos.value = all
    if (!all.some(repo => repo.language === langFilter.value)) langFilter.value = 'all'
    activityUnavailable.value = !evts
    events.value = evts || []
    localStorage.setItem('gh-user', u)
    if (evts) {
      try {
        localStorage.setItem(cacheKey(u), JSON.stringify({ ts: Date.now(), profile: prof, repos: all, events: evts }))
      } catch { /* 缓存空间不足时仍展示请求结果 */ }
    }
  } catch (e) {
    // 403 限流 / 断网时回退到旧缓存，不白屏
    const fallback = u === DEFAULT_USERNAME && u === snapshot.profile.login ? snapshot : null
    const stale = readCache(u, true) || fallback
    if (stale && !e.message.includes('404')) {
      profile.value = stale.profile
      repos.value = stale.repos
      events.value = stale.events || []
      const date = new Date(stale.ts).toLocaleString('zh-CN', { dateStyle: 'medium', timeStyle: 'short' })
      const reason = e.message.includes('403') ? 'GitHub 访问受限' : e.message.includes('401') ? 'Token 无效' : '同步失败'
      error.value = reason + '，当前展示 ' + date + (stale === snapshot ? ' 的公开快照' : ' 的缓存')
    } else {
      error.value = e.message.includes('404')
        ? `找不到用户「${u}」`
        : e.message.includes('403')
          ? 'GitHub 暂时拒绝了请求，可能已达访问限额。请稍后重试或设置 Token。'
          : `加载失败：${e.message}`
    }
  } finally {
    loading.value = false
  }
}

function applyUser(u) {
  const name = String(u).trim().replace(/^@/, '')
  if (!name || loading.value) return
  if (!/^[a-zA-Z0-9-]+$/.test(name)) return
  username.value = name
  search.value = ''
  langFilter.value = 'all'
  gotoSection('top')
  loadData(name)
}

onMounted(() => {
  document.documentElement.setAttribute('data-theme', theme.value)
  loadData(username.value)
  window.addEventListener('keydown', onGlobalKey)
})

/* ---------- ⌘K 命令面板 ---------- */
const paletteOpen = ref(false)

function onGlobalKey(e) {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    paletteOpen.value = !paletteOpen.value
  }
}

function gotoSection(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' })
}

/* ---------- 派生数据 ---------- */
const totalStars = computed(() => repos.value.reduce((s, r) => s + r.stargazers_count, 0))
const totalForks = computed(() => repos.value.reduce((s, r) => s + r.forks_count, 0))

const joinedYear = computed(() =>
  profile.value?.created_at ? new Date(profile.value.created_at).getFullYear() : null
)

const aboutItems = computed(() => {
  if (!profile.value) return []
  const p = profile.value
  const items = []
  if (joinedYear.value) items.push({ icon: CalendarDays, text: `${joinedYear.value} 年加入` })
  if (p.location) items.push({ icon: MapPin, text: p.location })
  if (p.company) items.push({ icon: Building, text: p.company.replace(/^@/, '') })
  if (p.blog) {
    const host = p.blog.replace(/^https?:\/\//, '').replace(/\/$/, '')
    items.push({ icon: Link, text: host, link: p.blog.match(/^https?:/) ? p.blog : `https://${p.blog}` })
  }
  return items
})

const languages = computed(() => {
  const map = new Map()
  for (const r of repos.value) {
    if (r.language) map.set(r.language, (map.get(r.language) || 0) + 1)
  }
  return [...map.entries()].sort((a, b) => b[1] - a[1])
})

// 语言分布条（按仓库数占比）
const langBars = computed(() => {
  const total = languages.value.reduce((s, [, n]) => s + n, 0)
  if (!total) return []
  return languages.value.map(([lang, count]) => ({
    lang,
    count,
    pct: Math.round((count / total) * 100),
    color: langColor(lang),
  }))
})

const filteredRepos = computed(() => {
  let list = repos.value
  const q = search.value.trim().toLowerCase()
  if (q) {
    list = list.filter(
      (r) =>
        r.name.toLowerCase().includes(q) ||
        (r.description || '').toLowerCase().includes(q)
    )
  }
  if (langFilter.value !== 'all') {
    list = list.filter((r) => r.language === langFilter.value)
  }
  const sorters = {
    stars: (a, b) => b.stargazers_count - a.stargazers_count,
    forks: (a, b) => b.forks_count - a.forks_count,
    name: (a, b) => a.name.localeCompare(b.name),
    updated: (a, b) => new Date(b.pushed_at) - new Date(a.pushed_at),
  }
  return [...list].sort(sorters[sortBy.value])
})

</script>

<template>
  <div id="top">
    <!-- ============ 导航 ============ -->
    <SiteNav
      :theme="theme"
      :username="username"
      :loading="loading"
      :show-token="showTokenBox"
      v-model:token-value="tokenInput"
      @toggle-theme="theme = theme === 'dark' ? 'light' : 'dark'"
      @refresh="loadData(username, true)"
      @toggle-token="showTokenBox = false; tokenInput = token"
      @save-token="applyToken"
      @open-palette="paletteOpen = true"
    />


    <main class="wrap">
      <section class="hero">
        <Landscape />
        <div class="identity">
          <img v-if="profile" :src="profile.avatar_url" alt="" />
          <div>
            <h1>{{ profile?.name || profile?.login || username }}</h1>
            <div class="details">
              <span v-if="profile?.name">@{{ profile.login }}</span>
              <component v-for="it in aboutItems" :key="it.text" :is="it.link ? 'a' : 'span'" :href="it.link">
                <component :is="it.icon" />{{ it.text }}
              </component>
            </div>
          </div>
        </div>
        <p>{{ profile?.bio || (username === DEFAULT_USERNAME ? SITE.heroSubtitle : '') }}</p>
        <a class="primary" :href="profile?.html_url || 'https://github.com/' + username" target="_blank" rel="noopener">
          查看 GitHub <ArrowUpRight />
        </a>
      </section>
      <div v-if="profile || loading" class="stats">
        <span><BookMarked /><b>{{ profile ? repos.length : '—' }}</b> 仓库</span>
        <span><Star /><b>{{ profile ? totalStars : '—' }}</b> Stars</span>
        <span><GitFork /><b>{{ profile ? totalForks : '—' }}</b> Forks</span>
        <span><Users /><b>{{ profile?.followers ?? '—' }}</b> 关注者</span>
      </div>
      <div v-if="error" role="alert" :class="['error-banner', { cached: profile }]">
        {{ error }}
        <button @click="loadData(username, true)":disabled="loading">重新同步</button>
        <button v-if="/受限|限额|Token|401/.test(error)" @click="showTokenBox = true">设置 Token</button>
      </div>

      <div v-if="profile || loading" class="columns">
        <section id="projects">
          <h2><BookMarked />开源项目 <small>{{ filteredRepos.length }}</small>
            <a :href="profile.html_url + '?tab=repositories'" v-if="profile" target="_blank" rel="noopener">全部仓库 <ArrowUpRight /></a>
          </h2>
          <p class="dim" v-if="profile?.public_repos > repos.length">仅统计最近更新的 {{ repos.length }} 个仓库</p>
          <div v-if="repos.length > 1 || search || langFilter !== 'all'" class="toolbar">
            <label class="search">
              <Search />
              <input type="search" v-model="search" placeholder="搜索项目…" aria-label="搜索项目" />
            </label>
            <select v-if="languages.length && languages[0][1] !== repos.length" aria-label="语言" v-model="langFilter">
              <option value="all">全部语言</option>
              <option v-for="[lang, n] in languages" :key="lang" :value="lang">
                {{ lang }} ({{ n }})
              </option>
            </select>
            <select aria-label="排序" v-model="sortBy">
              <option value="updated">最近更新</option>
              <option value="stars">最多 Star</option>
              <option value="forks">最多 Fork</option>
              <option value="name">按名称</option>
            </select>
          </div>
          <div class="repo-list">
            <div v-if="loading && !profile" class="empty">正在加载项目…</div>
            <template v-else>
              <RepoCard v-for="repo in filteredRepos.slice(0, limit)" :key="repo.id" :repo="repo" />
            </template>
            <div v-if="!loading && !filteredRepos.length" class="empty">
              {{ repos.length ? '没有匹配的项目' : error ? '无法显示仓库' : '暂无公开仓库' }}
              <button v-if="repos.length" @click="search = ''; langFilter = 'all'">清除筛选</button>
            </div>
          </div>
          <button v-if="limit < filteredRepos.length" class="more" @click="limit += pageSize">
            加载更多项目（剩余 {{ filteredRepos.length - limit }}）
          </button>
          <div v-if="langBars.length > 1" class="languages">
            <h3>语言分布</h3>
            <div class="bar">
              <span v-for="lb in langBars" :key="lb.lang" :style="{ flex: lb.count, background: lb.color }"></span>
            </div>
            <button v-for="lb in langBars" :key="lb.lang" @click="langFilter = lb.lang; gotoSection('projects')">
              <i class="dot" :style="{ background: lb.color }"></i>{{ lb.lang }} {{ lb.pct }}%
            </button>
          </div>
        </section>
        <section id="activity">
          <h2><Activity />近期动态</h2>
          <div v-if="loading && !profile" class="empty">正在加载动态…</div>
          <div v-else-if="activityUnavailable || !profile" class="empty">暂时无法获取动态</div>
          <template v-else>
            <ActivityHeatmap v-if="events.length" :events="events" />
            <ActivityFeed :events="events" />
          </template>
        </section>
      </div>
    </main>
    <SiteFooter :username="username" />

    <!-- ============ ⌘K 命令面板 ============ -->
    <CommandPalette
      :open="paletteOpen"
      :loading="loading"
      :username="username"
      @close="paletteOpen = false"
      @goto="gotoSection($event)"
      @toggle-theme="theme = theme === 'dark' ? 'light' : 'dark'"
      @refresh="loadData(username, true)"
      @open-token="showTokenBox = true; paletteOpen = false"
      @apply-user="applyUser($event)"
    />
  </div>
</template>