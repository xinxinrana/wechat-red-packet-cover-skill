# WeChat Red Packet Cover Skill

微信红包封面制作 Agent Skill：把 2026 官方制作规范、原始 PSD 模板、参考图和素材校验工具整理成可安装、可复用、可交付的项目。

适用于 Claude Code 及其他兼容 Agent Skills 结构的智能体。项目为中文文档，核心规范来自微信红包封面开放平台公开模板。

## 包含内容

- 标准 `SKILL.md`，覆盖封面图、封面挂件、气泡背景、气泡挂件、详情页和封面故事。
- 9 页官方《微信红包封面制作规范及设计模板使用说明》。
- 6 个未修改的官方 PSD 模板及其内嵌创作区。
- 23 张官方规范与 PSD 参考图。
- 详细图文规范、PSD 图层坐标表和交付检查清单。
- PSD 检查工具：读取主画布、智能对象和内嵌 PSB。
- 素材校验工具：检查静态图片、MP4 和 PNG 序列帧。
- 自动化测试与 GitHub Actions 校验。

![六类素材应用总览](references/images/00-六类素材应用总览.jpg)

## 下载发行版

在 [GitHub Releases](https://github.com/xinxinrana/wechat-red-packet-cover-skill/releases) 下载：

| 文件 | 用途 |
|---|---|
| `wechat-red-packet-cover-skill-v1.0.0.zip` | 完整 Skill 发行包，含文档、脚本、原始模板和参考图 |
| `wechat-red-packet-cover-originals-2026.zip` | 用户提供的原始压缩包，原样保留；发行资产使用英文文件名 |
| `SHA256SUMS.txt` | 发行文件 SHA-256 校验值 |

## 安装

### 使用 GitHub CLI

```bash
gh release download v1.0.0 --repo xinxinrana/wechat-red-packet-cover-skill --pattern 'wechat-red-packet-cover-skill-v1.0.0.zip'
```

```bash
unzip wechat-red-packet-cover-skill-v1.0.0.zip -d ~/.claude/skills
```

安装后应存在：

```text
~/.claude/skills/wechat-red-packet-cover/SKILL.md
```

重新启动或刷新智能体会话后使用。

### 从源码使用

```bash
git clone https://github.com/xinxinrana/wechat-red-packet-cover-skill.git
```

仓库包含约 98MiB 的官方 PDF 和多个 PSD；只需要安装 Skill 时，推荐下载发行包而不是克隆完整历史。

## 使用示例

```text
帮我制作一张静态微信红包封面，先按规范检查尺寸和安全区。
```

```text
检查这个封面挂件 PSD 的创作区、腰封遮挡区和导出尺寸。
```

```text
校验 cover.png、story.mp4 和封面 PNG 序列帧是否符合上传要求。
```

```text
根据官方模板整理一套包含封面图、气泡挂件和封面故事的交付文件。
```

## 项目结构

```text
wechat-red-packet-cover/
├── SKILL.md
├── README.md
├── LICENSE
├── NOTICE.md
├── CHANGELOG.md
├── original/
│   └── 红包封面设计模板-2026最新版/
│       ├── 红包封面制作规范.pdf
│       └── 6 个官方 PSD 模板
├── references/
│   ├── specifications.md
│   ├── psd-layouts.md
│   ├── review-checklist.md
│   └── images/                 # 23 张参考图
├── scripts/
│   ├── inspect_psd.py
│   ├── verify_assets.py
│   ├── build_release.py
│   └── requirements.txt
├── tests/
│   └── test_verify_assets.py
└── .github/workflows/validate.yml
```

## 核心尺寸速查

| 素材 | 上传 / 创作区尺寸 | 静态格式与大小 | 动态形式 |
|---|---:|---|---|
| 封面图 | 957×1278 px | PNG/JPG/JPEG，≤500KB | MP4 或 PNG 序列帧 |
| 封面挂件 | 1053×1746 px | PNG，≤300KB | PNG 序列帧 |
| 气泡背景图 | PSD 创作区 720×264 px | 平台默认取封面图 | 随封面素材 |
| 气泡挂件 | 480×384 px | PNG，≤300KB | 仅静态 |
| 红包详情页 | 957×1278 px | PNG/JPG/JPEG，≤500KB | MP4 或 PNG 序列帧 |
| 封面故事 | 750×1250 px | PNG/JPG/JPEG，≤300KB | MP4 |

完整参数、动态视频要求和坐标说明见 [references/specifications.md](references/specifications.md)。

## 本地工具

### 1. 安装依赖

```bash
python3 -m venv .venv
.venv/bin/pip install -r scripts/requirements.txt
```

### 2. 检查 PSD

```bash
.venv/bin/python scripts/inspect_psd.py original --output build/psd-report.json
```

导出预览：

```bash
.venv/bin/python scripts/inspect_psd.py original --output build/psd-report.json --previews build/previews
```

### 3. 校验素材

```bash
.venv/bin/python scripts/verify_assets.py cover /path/to/cover.png
.venv/bin/python scripts/verify_assets.py cover-pendant /path/to/pendant.png
.venv/bin/python scripts/verify_assets.py bubble-pendant /path/to/bubble-pendant.png
.venv/bin/python scripts/verify_assets.py detail /path/to/detail.png
.venv/bin/python scripts/verify_assets.py story /path/to/story.png
```

视频与 PNG 序列帧：

```bash
.venv/bin/python scripts/verify_assets.py cover-video /path/to/cover.mp4
.venv/bin/python scripts/verify_assets.py detail-video /path/to/detail.mp4
.venv/bin/python scripts/verify_assets.py story-video /path/to/story.mp4
.venv/bin/python scripts/verify_assets.py cover-sequence /path/to/cover-frames.zip
.venv/bin/python scripts/verify_assets.py cover-pendant-sequence /path/to/pendant-frames.zip
.venv/bin/python scripts/verify_assets.py detail-sequence /path/to/detail-frames.zip
```

视频检查需要 `ffprobe`（FFmpeg 的一部分）。脚本只读取本地文件，不访问网络、不上传素材。

## 构建发行包

```bash
python3 scripts/build_release.py --original-zip '/path/to/红包封面设计模板-2026最新版.zip' --version 1.0.0
```

生成的完整 Skill 包、英文命名的原始模板包和 `SHA256SUMS.txt` 位于 `dist/`。

## 测试

```bash
.venv/bin/python -m unittest discover -s tests -v
```

## 原始文件与许可

- `original/` 和 `references/images/` 中的微信官方文件与规范插图来源于用户提供的官方模板包，保留原始名称和内容。
- 官方素材的权利归原权利人所有，本项目不主张这些素材的所有权，也不为其附加 MIT 授权。
- 本项目原创的 Skill 文档、整理文本和脚本使用 [MIT License](LICENSE)。
- 详细来源与分发说明见 [NOTICE.md](NOTICE.md)。
- 本项目是社区整理工具，不代表微信官方出品或背书。

## 官方资料

[微信红包封面开放平台帮助文档](https://cover.weixin.qq.com/cgi-bin/mmcover-bin/readtemplate?t=page/index.html#/doc?page=introduce#%E5%B9%B3%E5%8F%B0%E4%BB%8B%E7%BB%8D)
