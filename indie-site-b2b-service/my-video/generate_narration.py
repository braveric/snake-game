#!/usr/bin/env python3
"""生成完整的中文旁白音频"""
import subprocess
import os

# 创建输出目录
output_dir = "/workspace/indie-site-b2b-service/my-video/assets/audio"
os.makedirs(output_dir, exist_ok=True)

# 所有场景的旁白文本
scenes = [
    {
        "id": "scene1",
        "text": "您是否被电商平台的高额佣金和激烈竞争所困扰？是时候拥有自己的独立站了。建立独立品牌，掌控客户数据，享受更高的利润空间。"
    },
    {
        "id": "scene2",
        "text": "我们提供全方位的独立站搭建服务：从域名注册到网站设计，从Shopify或WooCommerce建站到商品目录管理，从支付网关集成到物流系统对接。我们处理所有技术细节，让您专注于业务增长。"
    },
    {
        "id": "scene3",
        "text": "建站只是开始。我们的推广团队为您提供托管式营销服务：像素追踪和数据分析，搜索引擎优化，Facebook和Google广告投放，邮件营销自动化，以及内容营销策略。全程陪伴，确保您的独立站获得真实流量和订单。"
    },
    {
        "id": "scene4",
        "text": "为什么选择我们？经验丰富的专业团队，成熟的项目流程，从需求分析到网站上线，从流量获取到转化优化。我们提供完整的项目交付和持续的技术支持。"
    },
    {
        "id": "scene5",
        "text": "准备好开启您的独立站之旅了吗？立即联系我们，获取专业咨询和定制方案。让我们帮助您的品牌在数字时代脱颖而出。"
    }
]

# 为每个场景生成音频
temp_files = []
for scene in scenes:
    output_file = f"{output_dir}/{scene['id']}.mp3"
    temp_files.append(output_file)
    
    cmd = [
        "edge-tts",
        "--voice", "zh-CN-YunyangNeural",
        "--rate", "+0%",
        "--text", scene['text'],
        "--write-media", output_file
    ]
    
    print(f"生成 {scene['id']}...")
    result = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "PATH": f"{os.environ.get('HOME')}/.local/bin:{os.environ.get('PATH', '')}"})
    if result.returncode != 0:
        print(f"错误: {result.stderr}")
        exit(1)

# 使用ffmpeg合并所有音频片段
concat_file = f"{output_dir}/concat_list.txt"
with open(concat_file, 'w') as f:
    for temp_file in temp_files:
        f.write(f"file '{temp_file}'\n")

final_output = f"{output_dir}/narration-full.mp3"
concat_cmd = [
    "ffmpeg", "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", concat_file,
    "-c", "copy",
    final_output
]

print("合并音频片段...")
result = subprocess.run(concat_cmd, capture_output=True, text=True)
if result.returncode != 0:
    print(f"合并错误: {result.stderr}")
    exit(1)

# 检查最终音频时长
probe_cmd = [
    "ffprobe", "-v", "error",
    "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1",
    final_output
]
result = subprocess.run(probe_cmd, capture_output=True, text=True)
duration = float(result.stdout.strip())

print(f"\n完成！")
print(f"最终音频: {final_output}")
print(f"总时长: {duration:.2f}秒")

# 清理临时文件
os.remove(concat_file)
