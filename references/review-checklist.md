# 微信红包封面交付检查清单

## 文件与尺寸

- [ ] 封面图：957×1278px，PNG/JPG/JPEG，≤500KB。
- [ ] 封面挂件：1053×1746px，PNG，≤300KB。
- [ ] 气泡挂件：480×384px，PNG，≤300KB。
- [ ] 红包详情页：957×1278px，PNG/JPG/JPEG，≤500KB。
- [ ] 封面故事：750×1250px，PNG/JPG/JPEG，≤300KB。
- [ ] 封面、挂件和详情页按建议使用 sRGB。
- [ ] 没有导出带手机 UI 的整张 PSD 主画布。

## 安全区与图层

- [ ] 封面图和详情页底部弧形遮挡区没有关键内容。
- [ ] 封面挂件已按完整红色腰封遮挡区检查。
- [ ] 气泡挂件 `(0,96)–(480,312)` 内没有图案、阴影、发光或半透明像素。
- [ ] 布局参考、区域说明和辅助线图层均已隐藏或删除。
- [ ] 挂件 PNG 保留必要透明区域。

## 预览状态

- [ ] 气泡接收视角和发送视角均已检查。
- [ ] 详情页展开前和展开后均已检查。
- [ ] 封面故事展开前和展开后均已检查。
- [ ] 气泡小尺寸下仍能辨认主形象。
- [ ] 动态素材首帧、末帧和循环衔接正常。

## 动态素材

- [ ] 封面图/详情页 MP4：1–3 秒、≤30fps、≤3000kbit/s、H.264/AVC、YUV 4:2:0、≤20MB。
- [ ] 封面故事 MP4：宽≥720px、比例 3:5 至 16:9、≤15 秒、≤1600kbit/s、≤10MB。
- [ ] PNG 序列帧为 24–72 张，由 1–3 秒视频按 24fps 导出。
- [ ] 序列帧按 `00001.png`、`00002.png`……连续命名。
- [ ] 封面图/详情页序列帧单帧 957×1278px，ZIP≤50MB。
- [ ] 封面挂件序列帧单帧 1053×1746px，ZIP≤20MB。

## 审核

- [ ] 人物肖像、商标、他人作品的证明材料已准备。
- [ ] 没有自行绘制「开」按钮、昵称头像、弧形阴影、金额数字等微信固有元素。
- [ ] 没有店铺图、商品图、联系方式或诱导关注内容。
- [ ] 文字仅属于企业字号、商标名称、企业价值观或祝福语。

## 自动校验

```bash
.venv/bin/python scripts/verify_assets.py cover /path/to/cover.png
.venv/bin/python scripts/verify_assets.py cover-pendant /path/to/pendant.png
.venv/bin/python scripts/verify_assets.py bubble-pendant /path/to/bubble-pendant.png
.venv/bin/python scripts/verify_assets.py detail /path/to/detail.png
.venv/bin/python scripts/verify_assets.py story /path/to/story.png
.venv/bin/python scripts/verify_assets.py cover-video /path/to/cover.mp4
.venv/bin/python scripts/verify_assets.py story-video /path/to/story.mp4
.venv/bin/python scripts/verify_assets.py cover-sequence /path/to/frames.zip
```

自动校验不能代替 PSD 视觉预览和平台审核。
