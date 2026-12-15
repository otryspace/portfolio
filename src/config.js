// ============================================
// 站点配置 —— 改这里就能换成你自己的品牌
// ============================================

export const SITE = {
  name: 'otryspase',            // 站名
  logoText: 'ot',               // logo 里的字母
  tagline: '代码 × 创造',        // logo 旁的小字
  heroTitle: ['你好，我是', 'otryspase'],   // 首屏大标题（第二行渐变）
  heroSubtitle: '一个喜欢把想法变成代码的人。这里收录了我开源的项目、写过的代码和最近的动态。',
  aboutTitle: '关于我',
  aboutText: '热爱折腾开源与全栈开发，GitHub 上的每个仓库都是一次尝试。',
}

// GitHub 数据源
export const DEFAULT_USERNAME = 'otryspace'
export const API_BASE = 'https://api.github.com'
export const CACHE_MS = 10 * 60 * 1000 // 缓存 10 分钟