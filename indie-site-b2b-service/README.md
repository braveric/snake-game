# B2B独立站建设与推广服务宣传视频

这是一个专业的B2B服务宣传视频项目，使用HyperFrames制作。

## 项目信息

- **时长**: 120秒（2分钟）
- **分辨率**: 1920x1080 (16:9)
- **帧率**: 30fps
- **旁白**: 中文普通话（使用edge-tts生成）
- **字幕**: 中文同步字幕
- **风格**: 专业深蓝色B2B主题

## 视频结构

视频分为5个场景：

1. **开场引入（0-24秒）**: 平台依赖问题 vs 独立站优势对比
2. **建站服务（24-54秒）**: 全方位建站服务介绍（域名、设计、平台、支付、物流）
3. **推广服务（54-84秒）**: 托管式营销服务（数据分析、SEO、广告、邮件营销）
4. **我们的优势（84-108秒）**: 服务流程和团队优势展示
5. **行动号召（108-120秒）**: SiteForge品牌展示和联系呼吁

## 技术栈

- **视频框架**: HyperFrames
- **动画库**: GSAP 3.14.2
- **字体**: 
  - Montserrat (标题，专业几何Sans)
  - Noto Sans SC (中文显示)
- **TTS引擎**: edge-tts (Microsoft Edge Neural Voices)
  - 使用声音: `zh-CN-YunyangNeural` (专业可靠的男声)
- **配色方案**: Dark Premium调色板
  - 主背景: #0D1B2A (深蓝)
  - 次级背景: #1B263B
  - 强调色: #FFD60A (金黄)
  - 文字色: #E0E1DD (浅灰)

## 项目文件

```
my-video/
├── index.html              # 主视频组合（331行）
├── BRIEF.md               # 项目简介
├── SCRIPT.md              # 视频脚本
├── generate_narration.py  # 旁白生成脚本
├── assets/
│   └── audio/
│       ├── scene1.mp3     # 场景1旁白
│       ├── scene2.mp3     # 场景2旁白
│       ├── scene3.mp3     # 场景3旁白
│       ├── scene4.mp3     # 场景4旁白
│       ├── scene5.mp3     # 场景5旁白
│       └── narration-full.mp3  # 完整旁白（71.28秒）
└── renders/
    └── b2b-indie-site-promo.mp4  # 最终渲染视频（30.6 MB）
```

## 如何预览

```bash
cd my-video
npm run dev
# 在浏览器中打开 http://localhost:3000
```

## 如何渲染

```bash
cd my-video
npm run check    # 验证组合
npm run render   # 渲染为MP4
```

## 旁白生成

使用edge-tts生成中文旁白：

```bash
python3 generate_narration.py
```

该脚本会：
1. 为每个场景生成单独的MP3文件
2. 使用ffmpeg合并所有音频片段
3. 输出完整的旁白音频文件

### 使用的TTS引擎

**成功方案**: edge-tts (Microsoft Edge Neural Chinese Voices)
- 声音: zh-CN-YunyangNeural
- 特点: 专业、可靠、适合B2B场景
- 优势: 无需API密钥，质量高，安装简单

### 备选TTS方案

如果edge-tts失败，可尝试：
1. Kokoro Chinese TTS（需安装espeak-ng等系统依赖）
2. HeyGen API（需HEYGEN_API_KEY）
3. ElevenLabs API（需ELEVENLABS_API_KEY）

## 质量检查

- ✅ Lint检查通过（0错误，3警告）
- ✅ Runtime检查通过
- ✅ Layout检查通过
- ✅ Motion检查通过
- ✅ Contrast检查通过（42/42 WCAG AA）
- ✅ 最终时长: 120.0秒
- ✅ 包含音频流和视频流

## 警告说明

项目有3个非阻塞性警告：

1. **composition_file_too_large**: 主文件331行，建议拆分为子组合（可选优化）
2. **timeline_track_too_dense**: Track 1有5个元素（可选优化）
3. **google_fonts_import**: 使用Google Fonts（已在编译时嵌入）

这些警告不影响渲染质量和功能。

## 成果

- **最终视频**: `renders/b2b-indie-site-promo.mp4`
- **文件大小**: 30.6 MB
- **时长**: 2分钟整
- **音频**: ✅ 已包含中文旁白
- **字幕**: ✅ 同步中文字幕
- **渲染时间**: 20分52秒

---

**项目状态**: ✅ 完成
**TTS引擎**: edge-tts (成功)
**最终交付**: 包含完整中文旁白的120秒B2B宣传视频
