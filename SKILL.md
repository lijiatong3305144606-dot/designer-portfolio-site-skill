---
name: designer-portfolio-site
description: 用于快速创建或改造设计师作品集网站、设计师个人网站、求职作品集、品牌/视觉设计作品展示页、PDF 转网页作品集、项目详情大图流网站。适用于从作品集 PDF、简历、图片文件夹、项目资料或现有 Next.js 项目出发，沉淀为成品级作品集网站：强氛围首页、个人介绍/简历区、精选项目网格、Behance 式项目详情连续大图、项目预览弹窗、素材路径检查、隐私发布确认、移动端验收和常见避坑。
---

# 设计师作品集网站

## 使用目标

把作品集 PDF、简历、项目说明和图片素材，转化成一个能本地预览、结构完整、视觉完成度高的设计师作品集网站。不要机械复刻 PDF，也不要做成说明文档或模板站；作品图、节奏和观看路径要成为主角。

默认服务对象是求职型或个人品牌型设计师作品集，尤其适合品牌设计、视觉设计、包装设计、卡牌设计、海报设计、AIGC 辅助视觉探索等方向。

## 工作顺序

1. **审计输入**：先读项目说明、现有代码、PDF/简历、图片目录和真实文件名。详见 `references/01-input-audit.md`。
2. **整理内容**：把个人资料、项目资料、图片路径集中成结构化数据。详见 `references/03-content-system.md`。
3. **确定结构**：默认采用“首页封面 -> 个人介绍/简历 -> 精选项目 -> 作品列表 -> 项目详情 -> 联系方式”。详见 `references/02-site-structure.md`。
4. **建立视觉方向**：先定作品集气质，再写页面。详见 `references/04-visual-direction.md`。
5. **处理素材**：区分首页氛围图、项目卡片封面、详情大图、头像、二维码、简历 PDF。详见 `references/05-asset-workflow.md`。
6. **实现详情流**：项目详情页使用顶部项目信息 + 连续完整大图，必要时加灯箱。详见 `references/06-project-detail-flow.md`。
7. **接入交互**：处理首页锚点、内页跳转、项目预览弹窗、地址栏和返回位置。详见 `references/07-interaction-routing.md`。
8. **检查发布**：跑素材检查、桌面/手机验收、隐私确认。详见 `references/08-qa-release.md`。

## 资源

- 内容模板：`assets/portfolio-content-template.json`
- 完整示例：`assets/sample-portfolio-content.json`
- 素材检查：`python3 scripts/audit_portfolio_assets.py <项目目录> <内容JSON>`
- 匿名项目经验：`references/project-lessons.md`

## 必须避免

- 不要默认使用 PDF 作品集封面当网站首页。
- 不要把首页做成大段文字说明页。
- 不要裁切、拉伸、压扁项目详情图。
- 不要猜图片编号或引用不存在的文件。
- 不要编造客户、奖项、学校、公司、时间、工具、联系方式。
- 不要未经确认公开个人电话、邮箱、微信、二维码或简历 PDF。
- 不要把真实作品图、二维码、简历、客户素材写进开源 skill。

## Next.js 项目注意

如果目标项目使用 Next.js，写路由、metadata、图片、动态页面之前，先读本地 `node_modules/next/dist/docs/` 中对应说明。Next.js 版本差异可能很大，不要凭旧经验硬写。
