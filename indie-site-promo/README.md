# 独立站搭建和推广视频

关于如何建立和推广独立电商网站的2分钟讲解视频。

## 项目信息

- **时长**: 120秒
- **分辨率**: 1920x1080 (16:9)
- **语言**: 中文
- **视觉风格**: Blue Professional（高端商务风格，warm cream + cobalt blue配色）
- **音频**: 无声版本（完整字幕计时）

## 内容结构

12帧动画序列：

1. **Hook (8s)**: 为什么选择独立站 vs 平台店铺
2. **优势 (7s)**: 品牌、数据、利润、资产四大优势
3. **域名 (9s)**: Step 1 - 注册域名
4. **平台 (10s)**: Step 2 - 选择 Shopify/WooCommerce
5. **设计 (11s)**: Step 3 - 主题和产品（60%流量来自移动端）
6. **支付 (9s)**: Step 4 - 支付网关和物流（3步结账，70%购物车放弃率）
7. **追踪 (10s)**: 推广 Step 1 - Facebook/Google/TikTok Pixel
8. **SEO (11s)**: 推广 Step 2 - 关键词、页面优化、博客
9. **广告 (12s)**: 推广 Step 3 - Facebook/Google/TikTok付费广告（$50-100/天）
10. **邮件 (10s)**: 推广 Step 4 - 邮件营销（30%挽回率）+ 内容营销
11. **行动 (13s)**: 7天行动清单（Day 1-7具体任务）
12. **CTA (10s)**: 关键指标（转化率2-3%）+ 立即开始

## 文件结构

```
indie-site-promo/
├── BRIEF.md                    # 项目简介和需求
├── STORYBOARD.md              # 完整故事板（12帧详细视觉设计）
├── frame.md                   # Blue Professional设计系统
├── compositions/
│   └── frames/                # 12个HTML帧组件
│       ├── 01-hook.html
│       ├── 02-benefits.html
│       ├── ...
│       └── 12-cta-final.html
├── index.html                 # 主组合文件（120秒完整视频）
└── renders/
    └── indie-site-promo.mp4   # 最终渲染视频 (5.0MB)
```

## 如何预览

### 在浏览器中预览

```bash
cd indie-site-promo
npx hyperframes preview
```

浏览器将打开 `http://localhost:3030`，可以播放和逐帧预览视频。

### 检查组合

```bash
cd indie-site-promo
npm run check  # 或 npx hyperframes check
```

### 查看故事板

```bash
cd indie-site-promo
cat STORYBOARD.md
```

## 如何重新渲染

如果修改了任何帧，重新渲染：

```bash
cd indie-site-promo
npm run render  # 或以下完整命令：
npx hyperframes render --skill=faceless-explainer --quality high --output renders/indie-site-promo-v2.mp4
```

**渲染参数说明**:
- `--quality high`: 高质量输出（可选 `medium` 或 `low`）
- `--output`: 输出文件路径
- 渲染时间约3分钟（120秒视频 @ 30fps = 3600帧）

## 技术栈

- **HyperFrames**: HTML/CSS/JS 视频组合框架
- **GSAP 3.14**: 动画时间线引擎
- **Google Fonts**: Inter（正文）+ Space Grotesk（标题）
- **Node.js**: 构建和渲染工具链

## 设计规范

### 配色方案 (Blue Professional)

- `#fdfae7` - Warm cream canvas (背景)
- `#1e2bfa` - Cobalt blue (主要强调色)
- `#111111` - 近黑色文字
- `#6b6b6b` - 次要文字
- `#059669` - 正向指标（绿色）
- `#dc2626` - 负向/警告（红色）

### 字体层级

- **H1**: Space Grotesk 700, ~80-96px（大标题）
- **H2**: Space Grotesk 600, ~56-72px（帧标题）
- **H3**: Space Grotesk 600, ~42-48px（小节标题）
- **Body**: Inter 400, 24-32px（正文）
- **Stat**: Space Grotesk 700, 64-120px（数字指标）

### 动画规则

- **缓动曲线**: `power3.out`（长尾平滑）
- **时长**: 0.4-0.8s（快速简洁）
- **错开**: 0.3-0.5s（多元素序列进入）
- **保持**: 最终状态静止或微小抖动（避免无意义漂浮）

## 修改指南

### 修改单帧内容

1. 编辑 `compositions/frames/XX-name.html`
2. 运行 `npm run check` 确保无错误
3. 运行 `npm run render` 重新渲染

### 修改时长

1. 更新 `STORYBOARD.md` 中的 `duration` 字段
2. 更新对应 HTML 文件的 `data-duration` 属性
3. 调整 GSAP 时间线的关键帧时间
4. 运行 `npx hyperframes check` 验证
5. 重新渲染

### 修改配色

1. 编辑 `frame.md` 的 `colors` 部分
2. 在各帧 HTML 的 CSS 中更新对应颜色值
3. 重新渲染

## 性能指标

- **总帧数**: 3600 (120s × 30fps)
- **渲染时间**: ~3分钟（4核CPU）
- **文件大小**: 5.0MB（H.264高质量）
- **Lint**: 0 errors, 24 warnings（仅字体导入警告）
- **Check**: ✓ 全部通过

## 注意事项

1. **无音频**: TTS生成失败（Kokoro中文语音需要espeak-ng），项目标记为无声（`music: none`）。所有字幕时间已完整计时，可在后期添加配音。

2. **字体加载**: 使用Google Fonts CDN，首次渲染会下载字体。生产环境建议使用本地字体文件。

3. **浏览器兼容**: 需要现代浏览器支持 CSS Grid、Flexbox 和 GSAP 动画。

4. **修改限制**: 不要修改 `data-composition-id`、`data-start`、`data-track-index` 等HyperFrames核心属性，否则组合会失效。

## 许可

此项目作为演示用途创建。如需商业使用，请确保遵守相关字体和素材的许可协议。
