---
name: wechat-red-packet-cover
description: 制作、检查和交付微信红包封面素材。包含 2026 官方制作规范、六类原始 PSD 模板、23 张参考图、静态与动态导出参数、安全区坐标、审核清单及 PSD/素材校验脚本。用户提到微信红包封面、封面挂件、红包气泡、气泡挂件、红包详情页、封面故事、红包封面 PSD、957×1278 或封面上传规范时使用。
license: MIT
---

# 微信红包封面制作

## 工作原则

1. 先阅读 [references/specifications.md](references/specifications.md)，再确定素材尺寸、格式、安全区和预览状态。
2. 区分平台上传尺寸、PSD 创作区尺寸和主画布尺寸。不要导出带手机 UI 的整张主画布。
3. 需要 PSD 图层位置、展开偏移或安全区坐标时，查阅 [references/psd-layouts.md](references/psd-layouts.md)。
4. 官方原始模板位于 `original/红包封面设计模板-2026最新版/`。复制后修改，保留未修改的模板。
5. 官方参考图位于 `references/images/`。它们是规范插图，不是需要导出的封面素材。
6. 交付前按照 [references/review-checklist.md](references/review-checklist.md) 检查，并运行 `scripts/verify_assets.py`。

## 六类素材速查

| 素材 | 上传 / 创作区尺寸 | 静态要求 | 动态形式 |
|---|---:|---|---|
| 封面图 | 957×1278 px | PNG/JPG/JPEG，≤500KB | MP4 或 PNG 序列帧 |
| 封面挂件 | 1053×1746 px | PNG，≤300KB | PNG 序列帧 |
| 气泡背景图 | PSD 创作区 720×264 px | 平台默认取封面图；PDF 未单列上传限制 | 随封面素材 |
| 气泡挂件 | 480×384 px | PNG，≤300KB | 仅静态 |
| 红包详情页 | 957×1278 px | PNG/JPG/JPEG，≤500KB | MP4 或 PNG 序列帧 |
| 封面故事 | 750×1250 px | PNG/JPG/JPEG，≤300KB | MP4 |

## 制作流程

1. 确定需要封面图、封面挂件、气泡背景、气泡挂件、详情页和封面故事中的哪些素材。
2. 选择对应 PSD，双击 `可双击编辑-……` 智能对象进入创作区。
3. 打开布局参考层检查遮挡区；设计完成后，在导出前隐藏或删除参考层。
4. 在主 PSD 中检查接收/发送视角、展开前/展开后状态。
5. 从创作区导出，不把主画布预览尺寸当成上传尺寸。
6. 校验素材参数和文件大小，再检查审核要求。

### 必须注意的安全区

- 封面图和详情页：底部弧形遮挡区不能放关键内容。
- 封面挂件：按完整红色腰封遮挡区检查；主 PSD 遮挡参考层外接框为 `(144,1326)–(909,1626)`。
- 气泡挂件：480×384 画布中，`(0,96)–(480,312)` 为不可编辑区域，图案和效果像素不要进入。
- 详情页展开前：创作区向上偏移 321px。
- 封面故事展开前：创作区向上偏移 260px。

## 工具

### 检查 PSD 与智能对象

```bash
python3 -m venv .venv
.venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/inspect_psd.py original --output build/psd-report.json
```

添加 `--previews build/previews` 可导出主文档和创作区预览。

### 校验导出素材

```bash
.venv/bin/python scripts/verify_assets.py cover /path/to/cover.png
.venv/bin/python scripts/verify_assets.py cover-pendant /path/to/pendant.png
.venv/bin/python scripts/verify_assets.py bubble-pendant /path/to/bubble-pendant.png
.venv/bin/python scripts/verify_assets.py detail /path/to/detail.png
.venv/bin/python scripts/verify_assets.py story /path/to/story.png
```

视频与序列帧：

```bash
.venv/bin/python scripts/verify_assets.py cover-video /path/to/cover.mp4
.venv/bin/python scripts/verify_assets.py story-video /path/to/story.mp4
.venv/bin/python scripts/verify_assets.py cover-sequence /path/to/frames.zip
```

视频校验需要系统安装 `ffprobe`。脚本只在本地读取文件，不上传素材。

## 审核提醒

人物肖像、商标、他人作品需要相应证明材料。不要自行绘制微信红包固有 UI，不加入店铺图、商品图、联系方式或诱导关注内容。文字仅使用企业字号、商标名称、企业价值观或祝福语。
