#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import numpy as np

CJK_FONT_PATH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

print("=" * 60)
print("验证CJK字体和视频帧")
print("=" * 60)

# 测试渲染
test_text = "码农老郑工作室"
img = Image.new('RGB', (400, 100), (255, 255, 255))
draw = ImageDraw.Draw(img)

try:
    font = ImageFont.truetype(CJK_FONT_PATH, 48)
    draw.text((10, 20), test_text, font=font, fill=(0, 0, 0))
    pixels = np.array(img)
    black_pixels = np.sum(pixels < 128)
    print(f"测试文字 '{test_text}': {black_pixels} 个文字像素")
    if black_pixels > 100:
        print("✓ 中文渲染正常")
    else:
        print("✗ 中文渲染失败（豆腐块）")
except Exception as e:
    print(f"✗ 错误: {e}")

print()

# 检查帧
frames = [
    "scene1_pain.png",
    "scene2_amplify.png",
    "scene3_solution.png",
    "scene4_process.png",
    "scene5_value.png",
    "scene6_cta.png"
]

for filename in frames:
    try:
        img = Image.open(f"/workspace/frame_verification/{filename}")
        w, h = img.size
        pixels = np.array(img)
        colors = len(np.unique(pixels.reshape(-1, 3), axis=0))
        brightness = np.mean(pixels)
        print(f"{filename}: {w}x{h}, {colors} 色, 亮度{brightness:.1f}")
    except Exception as e:
        print(f"{filename}: 错误 - {e}")

print("=" * 60)
