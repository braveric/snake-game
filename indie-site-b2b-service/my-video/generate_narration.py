#!/usr/bin/env python3
"""生成完整的中文旁白音频 - 按场景时长匹配"""
import subprocess
import os
import sys

# 创建输出目录
output_dir = "/workspace/indie-site-b2b-service/my-video/assets/audio"
os.makedirs(output_dir, exist_ok=True)

# 所有场景的旁白文本及目标时长（略微缩短内容）
scenes = [
    {
        "id": "scene1",
        "start": 0,
        "duration": 24,
        "rate": "+20%",
        "text": "在当今的电商环境中，您是否深受平台高额佣金、激烈竞争和规则限制的困扰？平台卖家平均要支付百分之十五到三十的佣金。是时候做出改变了。建立自己的独立站，打造独立品牌，完全掌控客户数据，享受更高的利润空间。独立站是您品牌长期发展的关键。"
    },
    {
        "id": "scene2",
        "start": 24,
        "duration": 30,
        "rate": "+15%",
        "text": "码农老郑工作室提供端到端的独立站建设解决方案。我们的服务覆盖全流程：域名注册和品牌设计，基于Shopify、WooCommerce搭建专属网站，商品目录管理，集成Stripe、PayPal支付网关，对接物流体系，配置订单管理系统。我们的技术团队处理所有复杂细节，让您专注于业务拓展。从零到上线，平均三到四周。"
    },
    {
        "id": "scene3",
        "start": 54,
        "duration": 30,
        "rate": "+25%",
        "text": "建站只是第一步，真正的挑战在于获取流量和订单。码农老郑工作室的数字营销团队提供全托管式推广服务。我们部署Facebook Pixel和Google Analytics进行数据追踪，通过搜索引擎优化提升自然排名。我们的广告团队在Google Ads、Facebook、Instagram投放优化的广告，搭建自动化邮件营销培育客户。我们制定内容营销策略，建立品牌权威。每周提供数据报告，全程透明，确保预算产生实际流量和转化。"
    },
    {
        "id": "scene4",
        "start": 84,
        "duration": 24,
        "rate": "+20%",
        "text": "为什么选择码农老郑工作室？我们拥有五年以上跨境电商和独立站运营经验，服务过上百家企业客户。我们的服务流程成熟透明：从需求分析到网站上线，从流量获取到转化优化，每个环节都有专业团队负责。我们提供完整的项目交付文档和长达半年的免费技术支持。您的成功，就是我们的成功。"
    },
    {
        "id": "scene5",
        "start": 108,
        "duration": 12,
        "rate": "+15%",
        "text": "准备好开启您的独立站之旅了吗？立即联系码农老郑工作室，我们将为您提供免费的一对一咨询和定制化解决方案。让我们帮助您的品牌在数字时代脱颖而出。"
    }
]

print("=== 生成场景旁白音频（优化速度和内容）===\n")

# 为每个场景生成音频
total_speech_duration = 0
scene_durations = []

for scene in scenes:
    output_file = f"{output_dir}/{scene['id']}.mp3"
    
    # 使用指定速度生成
    cmd = [
        "edge-tts",
        "--voice", "zh-CN-YunyangNeural",
        "--rate", scene['rate'],
        "--text", scene['text'],
        "--write-media", output_file
    ]
    
    print(f"生成 {scene['id']} (目标: {scene['duration']}s, 速度: {scene['rate']})...")
    result = subprocess.run(
        cmd, 
        capture_output=True, 
        text=True, 
        env={**os.environ, "PATH": f"{os.environ.get('HOME')}/.local/bin:{os.environ.get('PATH', '')}"}
    )
    
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        sys.exit(1)
    
    # 检查生成的音频时长
    probe_cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        output_file
    ]
    result = subprocess.run(probe_cmd, capture_output=True, text=True)
    actual_duration = float(result.stdout.strip())
    total_speech_duration += actual_duration
    scene_durations.append(actual_duration)
    
    gap = scene['duration'] - actual_duration
    status = "✓" if abs(gap) < 3 else "⚠"
    print(f"  {status} 实际: {actual_duration:.2f}s | 目标: {scene['duration']}s | 差距: {gap:+.2f}s")

print(f"\n=== 总结 ===")
print(f"总语音时长: {total_speech_duration:.2f}s")
print(f"目标视频时长: 120s")
print(f"覆盖率: {(total_speech_duration/120*100):.1f}%")

# 生成字幕数据
print(f"\n=== 字幕时间轴数据 ===")
for i, scene in enumerate(scenes):
    print(f"{scene['id']}: {scene['start']}s - {scene['start'] + scene_durations[i]:.1f}s ({scene_durations[i]:.1f}s)")
    print(f"  内容: {scene['text'][:60]}...")

print(f"\n✓ 音频生成完成！")
print(f"  各场景音频将通过HyperFrames在正确时间点播放")
