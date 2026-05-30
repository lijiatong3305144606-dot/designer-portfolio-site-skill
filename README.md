# 设计师作品集网站 Skill

这是一个用于 Codex 的中文 skill，帮助从作品集 PDF、简历、项目说明和图片素材出发，快速规划并搭建设计师作品集网站。

它不是一个完整的网站源码模板，而是一套可复用的工作流、内容模板、避坑清单和素材检查脚本。

## 适合场景

- 设计师个人网站
- 求职作品集网站
- PDF 作品集转网页
- 品牌 / 视觉设计项目展示页
- Behance 式项目详情大图流
- 作品集发布前的素材和隐私检查

## 安装方式

把整个文件夹复制到 Codex skills 目录：

```bash
cp -R designer-portfolio-site-skill ~/.codex/skills/designer-portfolio-site
```

如果目标目录已经存在，请先手动确认是否要覆盖，避免丢失本地修改。

## 使用方式

在 Codex 里可以这样调用：

```text
使用 $designer-portfolio-site 根据我的 PDF、简历和作品图片，做一个完整的设计师作品集网站。
```

也可以用更具体的说法：

```text
使用 $designer-portfolio-site 帮我把这个设计师作品集 PDF 改造成一个可本地预览的网站。
```

## 素材检查脚本

脚本用于检查内容 JSON 中引用的图片、简历、头像、二维码等路径是否存在，并提醒公开信息风险。

```bash
python3 scripts/audit_portfolio_assets.py <项目目录> <内容JSON>
```

示例：

```bash
python3 scripts/audit_portfolio_assets.py ./my-portfolio ./content.json
```

脚本只做检查，不会修改项目文件。

## 目录结构

```text
designer-portfolio-site-skill/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── assets/
│   └── portfolio-content-template.json
├── references/
│   ├── build-playbook.md
│   ├── content-schema.md
│   └── gotchas-checklist.md
└── scripts/
    └── audit_portfolio_assets.py
```

## 隐私和版权提醒

开源仓库是公开内容。不要把以下内容提交到仓库：

- 真实手机号、邮箱、微信、二维码
- 身份证、银行卡、密码、密钥、令牌
- 未经授权的客户作品、商业素材、源文件
- 真实简历 PDF、合同、报价单
- 本机绝对路径或公司内部路径

如果需要公开示例，请使用虚构内容和占位素材。

## License

MIT
