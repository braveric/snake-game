#!/usr/bin/env python3
"""
B2B 外贸独立站推广视频生成器
9:16 竖版，~45秒，中文语音+字幕
"""

import os
from gtts import gTTS
from moviepy.editor import (
    VideoClip, TextClip, CompositeVideoClip, 
    AudioFileClip, ColorClip, concatenate_videoclips
)
from moviepy.video.fx.all import fadein, fadeout
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# 视频配置
WIDTH = 1080
HEIGHT = 1920
FPS = 30
BG_COLOR = (15, 15, 25)  # 深色背景

# 完整配音文本（按时间线分段）
VOICEOVER_SEGMENTS = [
    {
        "text": "花钱做了外贸独立站，却一直没有客户询盘？",
        "start": 0,
        "end": 5,
        "caption": "有网站，不等于有客户"
    },
    {
        "text": "网站只是开始。没有关键词布局，没有稳定流量，再好的产品也很难被海外客户看到。",
        "start": 5,
        "end": 11,
        "caption": "找不到你，客户就会选择同行"
    },
    {
        "text": "我们为外贸企业提供从市场定位、网站优化，到 SEO、Google 广告和询盘转化的一站式推广服务。",
        "start": 11,
        "end": 18,
        "caption": "外贸独立站一站式推广"
    },
    {
        "text": "让海外客户通过搜索找到你、了解你的产品、信任你的实力，并主动提交采购需求。",
        "start": 18,
        "end": 29,
        "captions": ["搜索曝光", "精准访问", "建立信任", "获取询盘"]
    },
    {
        "text": "不只是增加访问量，更关注流量是否精准、页面是否转化，以及每一笔推广预算的实际效果。",
        "start": 29,
        "end": 38,
        "caption": "用数据持续优化推广效果"
    },
    {
        "text": "如果你是外贸工厂或跨境企业，想通过独立站开发海外客户，现在就联系我们，获取专属推广方案。",
        "start": 38,
        "end": 45,
        "caption": "让独立站真正成为你的海外获客渠道",
        "buttons": ["免费诊断网站", "获取推广方案"]
    }
]

# 全文配音
FULL_VOICEOVER = "".join([seg["text"] for seg in VOICEOVER_SEGMENTS])


def generate_voiceover():
    """生成中文配音"""
    output_file = "voiceover.mp3"
    
    # 使用 gTTS 生成中文语音
    tts = gTTS(text=FULL_VOICEOVER, lang='zh-cn', slow=False)
    tts.save(output_file)
    
    print(f"✓ 配音已生成: {output_file}")
    return output_file


def create_text_image(text, font_size=60, color=(255, 255, 255), bold=False, max_width=900):
    """创建文本图像 (返回RGB格式)"""
    img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)
    
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
    except:
        font = ImageFont.load_default()
    
    # 多行文本处理
    lines = []
    words = text
    current_line = ""
    
    for char in words:
        test_line = current_line + char
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] > max_width:
            if current_line:
                lines.append(current_line)
            current_line = char
        else:
            current_line = test_line
    
    if current_line:
        lines.append(current_line)
    
    # 绘制文本
    line_height = font_size + 20
    total_height = len(lines) * line_height
    y = (HEIGHT - total_height) // 2
    
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        text_width = bbox[2] - bbox[0]
        x = (WIDTH - text_width) // 2
        
        # 添加阴影效果
        draw.text((x+2, y+2), line, font=font, fill=(0, 0, 0))
        draw.text((x, y), line, font=font, fill=color)
        y += line_height
    
    return np.array(img)


def create_scene_pain(duration):
    """场景1: 痛点 (0-5s)"""
    clips = []
    
    # 背景
    bg = ColorClip(size=(WIDTH, HEIGHT), color=BG_COLOR, duration=duration)
    clips.append(bg)
    
    # 中央网站图标 (简化的矩形代表网站)
    def make_website_frame(t):
        img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        # 绘制网站框
        site_width, site_height = 400, 600
        x = (WIDTH - site_width) // 2
        y = (HEIGHT - site_height) // 2 - 100
        draw.rectangle([x, y, x+site_width, y+site_height], 
                      outline=(100, 100, 120), width=4, fill=(30, 30, 40))
        
        # 访问量计数器 (个位数)
        font_size = 48
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
        except:
            font = ImageFont.load_default()
        
        visit_text = "Visits: 7"
        bbox = draw.textbbox((0, 0), visit_text, font=font)
        text_x = WIDTH // 2 - (bbox[2] - bbox[0]) // 2
        draw.text((text_x, y + 30), visit_text, font=font, fill=(180, 50, 50))
        
        return np.array(img)
    
    website_clip = VideoClip(make_website_frame, duration=duration)
    clips.append(website_clip)
    
    # 三个标签: 没流量 / 没排名 / 没询盘
    labels = ["没流量", "没排名", "没询盘"]
    label_colors = [(220, 60, 60), (220, 100, 60), (220, 140, 60)]
    
    for i, (label, color) in enumerate(zip(labels, label_colors)):
        label_img = create_text_image(label, font_size=50, color=color, max_width=300)
        
        y_pos = 1200 + i * 120
        label_clip = (VideoClip(lambda t, img=label_img: img, duration=duration)
                     .set_position(('center', y_pos)))
        clips.append(label_clip)
    
    # 底部主字幕
    caption_img = create_text_image("有网站，不等于有客户", font_size=52, color=(255, 255, 100))
    caption_clip = (VideoClip(lambda t: caption_img, duration=duration)
                   .set_position(('center', HEIGHT - 200)))
    clips.append(caption_clip)
    
    return CompositeVideoClip(clips, size=(WIDTH, HEIGHT))


def create_scene_amplify(duration):
    """场景2: 放大问题 (5-11s)"""
    clips = []
    
    bg = ColorClip(size=(WIDTH, HEIGHT), color=BG_COLOR, duration=duration)
    clips.append(bg)
    
    # 模拟搜索结果页面
    def make_serp_frame(t):
        img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
            title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
        except:
            font = title_font = ImageFont.load_default()
        
        # 搜索框
        draw.rectangle([80, 100, WIDTH-80, 180], outline=(200, 200, 200), width=3, fill=(40, 40, 50))
        draw.text((120, 125), "search: manufacturing supplier", font=font, fill=(200, 200, 200))
        
        # 多个搜索结果 (滚动效果)
        scroll_offset = int(t * 150) % 400
        
        for i in range(8):
            y = 280 + i * 160 - scroll_offset
            if -100 < y < HEIGHT:
                # 结果条目背景
                draw.rectangle([60, y, WIDTH-60, y+140], fill=(35, 35, 45), outline=(80, 80, 90), width=2)
                draw.text((90, y+15), f"Competitor Website {i+1}", font=title_font, fill=(100, 150, 250))
                draw.text((90, y+65), "Product description and details...", font=font, fill=(160, 160, 170))
                draw.text((90, y+100), "www.competitor-site.com", font=font, fill=(100, 200, 100))
        
        return np.array(img)
    
    serp_clip = VideoClip(make_serp_frame, duration=duration)
    clips.append(serp_clip)
    
    # 字幕
    caption_img = create_text_image("找不到你，客户就会选择同行", font_size=50, color=(255, 180, 80))
    caption_clip = (VideoClip(lambda t: caption_img, duration=duration)
                   .set_position(('center', HEIGHT - 180)))
    clips.append(caption_clip)
    
    return CompositeVideoClip(clips, size=(WIDTH, HEIGHT))


def create_scene_solution(duration):
    """场景3: 解决方案 (11-18s)"""
    clips = []
    
    bg = ColorClip(size=(WIDTH, HEIGHT), color=BG_COLOR, duration=duration)
    clips.append(bg)
    
    # 五个模块点亮
    modules = ["市场分析", "关键词布局", "Google SEO", "广告投放", "询盘转化"]
    module_colors = [(80, 150, 255), (100, 180, 255), (120, 200, 255), (140, 220, 255), (160, 240, 255)]
    
    def make_modules_frame(t):
        img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
        except:
            font = ImageFont.load_default()
        
        # 标题
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 56)
        draw.text((WIDTH//2 - 180, 150), "一站式服务", font=title_font, fill=(255, 255, 255))
        
        # 五个模块逐个点亮
        for i, (module, color) in enumerate(zip(modules, module_colors)):
            y = 350 + i * 180
            
            # 点亮效果
            light_progress = min(1.0, max(0, (t - i * 0.3) * 3))
            alpha = int(light_progress * 255)
            
            if light_progress > 0:
                # 模块框
                module_color = tuple(int(c * light_progress) for c in color)
                draw.rectangle([120, y, WIDTH-120, y+140], 
                             fill=(30, 30, 40), outline=module_color, width=4)
                
                # 文字
                bbox = draw.textbbox((0, 0), module, font=font)
                text_x = WIDTH // 2 - (bbox[2] - bbox[0]) // 2
                draw.text((text_x, y + 40), module, font=font, fill=(255, 255, 255, alpha))
        
        return np.array(img)
    
    modules_clip = VideoClip(make_modules_frame, duration=duration)
    clips.append(modules_clip)
    
    # 字幕
    caption_img = create_text_image("外贸独立站一站式推广", font_size=50, color=(100, 255, 200))
    caption_clip = (VideoClip(lambda t: caption_img, duration=duration)
                   .set_position(('center', HEIGHT - 180)))
    clips.append(caption_clip)
    
    return CompositeVideoClip(clips, size=(WIDTH, HEIGHT))


def create_scene_process(duration):
    """场景4: 流程 (18-29s)"""
    clips = []
    
    bg = ColorClip(size=(WIDTH, HEIGHT), color=BG_COLOR, duration=duration)
    clips.append(bg)
    
    # 流程步骤
    steps = [
        ("搜索曝光", 0, 2.5),
        ("精准访问", 2.5, 5.5),
        ("建立信任", 5.5, 8.5),
        ("获取询盘", 8.5, 11)
    ]
    
    def make_process_frame(t):
        img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
        except:
            font = ImageFont.load_default()
        
        # 显示当前步骤
        current_step_idx = 0
        for i, (step, start, end) in enumerate(steps):
            if start <= t < end:
                current_step_idx = i
                break
        
        # 流程图
        step_height = 300
        for i, (step, _, _) in enumerate(steps):
            y = 400 + i * step_height
            
            # 高亮当前步骤
            if i == current_step_idx:
                color = (100, 200, 255)
                fill = (40, 60, 80)
            elif i < current_step_idx:
                color = (80, 150, 200)
                fill = (30, 40, 50)
            else:
                color = (60, 60, 70)
                fill = (25, 25, 35)
            
            # 步骤圆圈
            cx = WIDTH // 2
            draw.ellipse([cx-60, y-60, cx+60, y+60], fill=fill, outline=color, width=6)
            
            # 步骤编号
            num_text = str(i+1)
            draw.text((cx-15, y-25), num_text, font=font, fill=(255, 255, 255))
            
            # 步骤名称
            bbox = draw.textbbox((0, 0), step, font=font)
            text_x = WIDTH // 2 - (bbox[2] - bbox[0]) // 2
            draw.text((text_x, y + 80), step, font=font, fill=(255, 255, 255))
            
            # 连接线
            if i < len(steps) - 1:
                draw.line([cx, y+65, cx, y+235], fill=color, width=4)
        
        return np.array(img)
    
    process_clip = VideoClip(make_process_frame, duration=duration)
    clips.append(process_clip)
    
    return CompositeVideoClip(clips, size=(WIDTH, HEIGHT))


def create_scene_value(duration):
    """场景5: 价值 (29-38s)"""
    clips = []
    
    bg = ColorClip(size=(WIDTH, HEIGHT), color=BG_COLOR, duration=duration)
    clips.append(bg)
    
    # 数据仪表盘
    def make_dashboard_frame(t):
        img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 38)
            small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
        except:
            font = small_font = ImageFont.load_default()
        
        # 标题
        draw.text((WIDTH//2 - 150, 120), "数据监控", font=font, fill=(255, 255, 255))
        
        # 四个数据卡片
        cards = [
            ("访问量", "↑ 285%", (100, 200, 150)),
            ("排名提升", "Top 3", (120, 150, 255)),
            ("询盘数", "+47", (255, 180, 100)),
            ("转化率", "8.2%", (200, 100, 255))
        ]
        
        for i, (title, value, color) in enumerate(cards):
            row = i // 2
            col = i % 2
            x = 100 + col * 480
            y = 350 + row * 400
            
            # 卡片背景
            draw.rectangle([x, y, x+400, y+300], fill=(35, 40, 50), outline=color, width=3)
            
            # 标题
            draw.text((x+30, y+30), title, font=small_font, fill=(200, 200, 200))
            
            # 数值 (动画增长)
            progress = min(1.0, t / duration)
            draw.text((x+50, y+120), value, font=font, fill=color)
            
            # 简单图表线
            chart_y = y + 220
            for j in range(10):
                chart_x = x + 40 + j * 35
                bar_height = int(50 + 50 * progress * (0.5 + 0.5 * (j / 10)))
                draw.rectangle([chart_x, chart_y - bar_height, chart_x + 25, chart_y],
                             fill=color)
        
        return np.array(img)
    
    dashboard_clip = VideoClip(make_dashboard_frame, duration=duration)
    clips.append(dashboard_clip)
    
    # 字幕
    caption_img = create_text_image("用数据持续优化推广效果", font_size=48, color=(150, 255, 200))
    caption_clip = (VideoClip(lambda t: caption_img, duration=duration)
                   .set_position(('center', HEIGHT - 180)))
    clips.append(caption_clip)
    
    return CompositeVideoClip(clips, size=(WIDTH, HEIGHT))


def create_scene_cta(duration):
    """场景6: 行动召唤 (38-45s)"""
    clips = []
    
    bg = ColorClip(size=(WIDTH, HEIGHT), color=BG_COLOR, duration=duration)
    clips.append(bg)
    
    def make_cta_frame(t):
        img = Image.new('RGB', (WIDTH, HEIGHT), BG_COLOR)
        draw = ImageDraw.Draw(img)
        
        try:
            brand_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 72)
            caption_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42)
            button_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
        except:
            brand_font = caption_font = button_font = ImageFont.load_default()
        
        # 品牌名居中
        brand_text = "码农老郑工作室"
        bbox = draw.textbbox((0, 0), brand_text, font=brand_font)
        brand_x = WIDTH // 2 - (bbox[2] - bbox[0]) // 2
        draw.text((brand_x, 500), brand_text, font=brand_font, fill=(100, 200, 255))
        
        # 主字幕
        caption_text = "让独立站真正成为你的"
        bbox = draw.textbbox((0, 0), caption_text, font=caption_font)
        caption_x = WIDTH // 2 - (bbox[2] - bbox[0]) // 2
        draw.text((caption_x, 700), caption_text, font=caption_font, fill=(255, 255, 255))
        
        caption_text2 = "海外获客渠道"
        bbox2 = draw.textbbox((0, 0), caption_text2, font=caption_font)
        caption_x2 = WIDTH // 2 - (bbox2[2] - bbox2[0]) // 2
        draw.text((caption_x2, 770), caption_text2, font=caption_font, fill=(255, 255, 255))
        
        # 两个按钮
        buttons = ["免费诊断网站", "获取推广方案"]
        button_colors = [(100, 180, 255), (255, 150, 80)]
        
        for i, (btn_text, btn_color) in enumerate(zip(buttons, button_colors)):
            y = 950 + i * 180
            
            # 按钮背景
            draw.rectangle([140, y, WIDTH-140, y+130], fill=btn_color, outline=(255, 255, 255), width=3)
            
            # 按钮文字
            bbox = draw.textbbox((0, 0), btn_text, font=button_font)
            btn_x = WIDTH // 2 - (bbox[2] - bbox[0]) // 2
            draw.text((btn_x, y+35), btn_text, font=button_font, fill=(255, 255, 255))
        
        return np.array(img)
    
    cta_clip = VideoClip(make_cta_frame, duration=duration)
    clips.append(cta_clip)
    
    return CompositeVideoClip(clips, size=(WIDTH, HEIGHT))


def generate_video():
    """生成完整视频"""
    print("开始生成视频场景...")
    
    # 检查是否有加速后的音频
    audio_file = "voiceover_fast.mp3" if os.path.exists("voiceover_fast.mp3") else "voiceover.mp3"
    
    # 获取实际音频时长
    if os.path.exists(audio_file):
        audio = AudioFileClip(audio_file)
        target_duration = audio.duration
        audio.close()
        print(f"音频时长: {target_duration:.1f}s")
    else:
        target_duration = 45.0
    
    # 按音频时长比例调整场景时间
    # 原计划: 0-5, 5-11(6s), 11-18(7s), 18-29(11s), 29-38(9s), 38-45(7s) 总45s
    ratio = target_duration / 45.0
    
    scene_durations = [
        5 * ratio,   # 场景1
        6 * ratio,   # 场景2
        7 * ratio,   # 场景3
        11 * ratio,  # 场景4
        9 * ratio,   # 场景5
        7 * ratio    # 场景6
    ]
    
    # 创建各个场景
    scene1 = create_scene_pain(scene_durations[0])
    print(f"✓ 场景1: 痛点 (0-{scene_durations[0]:.1f}s)")
    
    scene2 = create_scene_amplify(scene_durations[1])
    print(f"✓ 场景2: 放大问题 ({scene_durations[0]:.1f}-{sum(scene_durations[:2]):.1f}s)")
    
    scene3 = create_scene_solution(scene_durations[2])
    print(f"✓ 场景3: 解决方案 ({sum(scene_durations[:2]):.1f}-{sum(scene_durations[:3]):.1f}s)")
    
    scene4 = create_scene_process(scene_durations[3])
    print(f"✓ 场景4: 流程 ({sum(scene_durations[:3]):.1f}-{sum(scene_durations[:4]):.1f}s)")
    
    scene5 = create_scene_value(scene_durations[4])
    print(f"✓ 场景5: 价值 ({sum(scene_durations[:4]):.1f}-{sum(scene_durations[:5]):.1f}s)")
    
    scene6 = create_scene_cta(scene_durations[5])
    print(f"✓ 场景6: CTA ({sum(scene_durations[:5]):.1f}-{sum(scene_durations):.1f}s)")
    
    # 合并场景
    print("合并场景...")
    final_video = concatenate_videoclips([scene1, scene2, scene3, scene4, scene5, scene6])
    
    # 添加音频
    if os.path.exists(audio_file):
        print(f"添加配音 ({audio_file})...")
        audio = AudioFileClip(audio_file)
        
        # 确保视频和音频长度一致
        if abs(final_video.duration - audio.duration) > 0.5:
            print(f"⚠ 警告: 视频时长 {final_video.duration:.1f}s 与音频 {audio.duration:.1f}s 不匹配")
        
        final_video = final_video.set_audio(audio)
    
    # 输出视频
    output_file = "b2b_promo_vertical.mp4"
    print(f"渲染视频到 {output_file}...")
    
    final_video.write_videofile(
        output_file,
        fps=FPS,
        codec='libx264',
        audio_codec='aac',
        preset='medium',
        bitrate='4000k'
    )
    
    print(f"\n✅ 视频生成完成!")
    print(f"   文件: {output_file}")
    print(f"   分辨率: {WIDTH}x{HEIGHT} (9:16)")
    print(f"   时长: {final_video.duration:.1f}s")
    
    if os.path.exists(audio_file):
        audio_clip = AudioFileClip(audio_file)
        print(f"   配音时长: {audio_clip.duration:.1f}s")
        audio_clip.close()
    
    final_video.close()


def main():
    """主函数"""
    print("=" * 60)
    print("码农老郑工作室 - B2B外贸独立站推广视频生成器")
    print("=" * 60)
    
    # 1. 生成配音
    print("\n[1/2] 生成中文配音...")
    generate_voiceover()
    
    # 2. 生成视频
    print("\n[2/2] 生成视频...")
    generate_video()
    
    print("\n" + "=" * 60)
    print("全部完成! 🎉")
    print("=" * 60)


if __name__ == "__main__":
    main()
