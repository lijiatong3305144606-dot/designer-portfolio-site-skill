# 设计师作品集网站 Skill

这是一个用于 Codex 的中文 skill，帮助把作品集 PDF、简历、项目说明和图片素材，整理成成品级设计师作品集网站。

它不是完整网站源码模板，而是一套可复用的建站工作流：输入审计、内容整理、页面结构、视觉方向、项目详情大图流、交互路由、素材检查和发布前隐私验收。

## 适合场景

- 设计师个人网站
- 求职作品集网站
- PDF 作品集转网页
- 品牌 / 视觉 / 包装 / 海报作品展示
- AIGC 辅助视觉探索作品集
- Behance 式项目详情大图流

## 安装方式

把整个仓库复制到 Codex skills 目录：

```bash
cp -R designer-portfolio-site-skill ~/.codex/skills/designer-portfolio-site
```

如果目标目录已经存在，请先确认是否要覆盖本地修改。

## 使用方式

在 Codex 里可以这样调用：

```text
使用 $designer-portfolio-site 根据我的 PDF、简历和作品图片，做一个完整的设计师作品集网站。
```

也可以更具体：

```text
使用 $designer-portfolio-site 帮我把这个设计师作品集 PDF 改造成一个可本地预览的网站，并检查发布前隐私风险。
```

## 推荐工作流

1. 先按 `references/01-input-audit.md` 列出真实素材和现有代码结构。
2. 用 `assets/portfolio-content-template.json` 整理内容。
3. 参考 `references/02-site-structure.md` 和 `references/04-visual-direction.md` 建立页面结构和气质。
4. 按 `references/05-asset-workflow.md` 区分首页图、封面图、详情图、头像、二维码和简历。
5. 按 `references/06-project-detail-flow.md` 做项目详情连续大图流。
6. 按 `references/07-interaction-routing.md` 处理锚点、弹窗和返回位置。
7. 运行检查脚本并按 `references/08-qa-release.md` 验收。

## 素材检查脚本

```bash
python3 scripts/audit_portfolio_assets.py <项目目录> <内容JSON>
```

示例：

```bash
python3 scripts/audit_portfolio_assets.py ./my-portfolio ./content.json
```

脚本只做检查，不会修改项目文件。它会提示缺图、重复 slug、空 gallery、公开简历/二维码、未确认联系方式、疑似真实手机号/邮箱/密钥和本机路径。

## 目录结构

```text
designer-portfolio-site-skill/
├── SKILL.md
├── agents/openai.yaml
├── assets/
│   ├── portfolio-content-template.json
│   └── sample-portfolio-content.json
├── references/
│   ├── 01-input-audit.md
│   ├── 02-site-structure.md
│   ├── 03-content-system.md
│   ├── 04-visual-direction.md
│   ├── 05-asset-workflow.md
│   ├── 06-project-detail-flow.md
│   ├── 07-interaction-routing.md
│   ├── 08-qa-release.md
│   └── project-lessons.md
└── scripts/audit_portfolio_assets.py
```

## 隐私和版权提醒

不要把以下内容提交到公开仓库：

- 真实手机号、邮箱、微信、二维码
- 身份证、银行卡、密码、密钥、令牌
- 未经授权的客户作品、商业素材、源文件
- 真实简历 PDF、合同、报价单
- 本机绝对路径或公司内部路径

公开示例请使用虚构内容和占位素材。

## License

MIT
