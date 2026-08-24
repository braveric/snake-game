#!/usr/bin/env python3
"""
B2B 外贸独立站推广视频生成器 V2 - 高质量版本
9:16 竖版，~45秒，专业视觉设计
"""

import os
import math
from gtts import gTTS
from moviepy.editor import (
    VideoClip, TextClip, CompositeVideoClip, 
    AudioFileClip, ColorClip, concatenate_videoclips
)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

# 视频配置
WIDTH = 1080
HEIGHT = 1920
FPS = 30

# CJK字体路径
CJK_FONT_PATH = "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"

# 配音文本
FULL_VOICEOVER = "花钱做了外贸独立站，却一直没有客户询盘？网站只是开始。没有关键词布局，没有稳定流量，再好的产品也很难被海外客户看到。我们为外贸企业提供从市场定位、网站优化，到 SEO、Google 广告和询盘转化的一站式推广服务。让海外客户通过搜索找到你、了解你的产品、信任你的实力，并主动提交采购需求。不只是增加访问量，更关注流量是否精准、页面是否转化，以及每一笔推广预算的实际效果。如果你是外贸工厂或跨境企业，想通过独立站开发海外客户，现在就联系我们，获取专属推广方案。"


def create_gradient_bg(color1, color2, angle=0):
    """创建渐变背景"""
    img = Image.new('RGB', (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(img)
    
    # 垂直渐变
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))
    
    return img


def draw_grid_bg(img, spacing=60, color=(40, 40, 60), alpha=80):
    """添加网格背景"""
    overlay = Image.new('RGBA', (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    # 垂直线
    for x in range(0, WIDTH, spacing):
        draw.line([(x, 0), (x, HEIGHT)], fill=color + (alpha,), width=1)
    
    # 水平线
    for y in range(0, HEIGHT, spacing):
        draw.line([(0, y), (WIDTH, y)], fill=color + (alpha,), width=1)
    
    # 合并
    img_rgba = img.convert('RGBA')
    img_rgba.paste(overlay, (0, 0), overlay)
    return img_rgba.convert('RGB')


def draw_glow_card(draw, x, y, w, h, color, glow_size=8):
    """绘制带光晕的卡片"""
    # 外层光晕
    for i in range(glow_size, 0, -1):
        alpha = int(100 * (1 - i / glow_size))
        draw.rectangle([x-i, y-i, x+w+i, y+h+i], 
                      outline=color + (alpha,), width=2)
    
    # 主卡片
    draw.rectangle([x, y, x+w, y+h], 
                  fill=(25, 30, 45, 220), 
                  outline=color + (255,), width=3)


def create_scene_pain(duration):
    """场景1: 痛点 (0-5s) - 深色渐变背景 + 卡片式设计"""
    def make_frame(t):
        # 深蓝渐变背景
        img = create_gradient_bg((10, 15, 30), (20, 25, 40))
        img = draw_grid_bg(img, spacing=80, alpha=40)
        img_rgba = img.convert('RGBA')
        draw = ImageDraw.Draw(img_rgba)
        
        try:
            title_font = ImageFont.truetype(CJK_FONT_PATH, 68)
            label_font = ImageFont.truetype(CJK_FONT_PATH, 52)
            small_font = ImageFont.truetype(CJK_FONT_PATH, 38)
            caption_font = ImageFont.truetype(CJK_FONT_PATH, 56)
        except:
            title_font = label_font = small_font = caption_font = ImageFont.load_default()
        
        # 标题
        title = "外贸独立站困境"
        bbox = draw.textbbox((0, 0), title, font=title_font)
        title_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        draw.text((title_x, 200), title, font=title_font, fill=(255, 255, 255, 255))
        
        # 中央网站卡片
        card_w, card_h = 800, 700
        card_x = (WIDTH - card_w) // 2
        card_y = 450
        
        # 绘制卡片
        draw_glow_card(draw, card_x, card_y, card_w, card_h, (220, 60, 60))
        
        # 网站图标
        icon_size = 200
        icon_x = WIDTH // 2 - icon_size // 2
        icon_y = card_y + 80
        draw.rectangle([icon_x, icon_y, icon_x + icon_size, icon_y + icon_size],
                      fill=(40, 45, 65, 255), outline=(100, 110, 140, 255), width=4)
        
        # 访问量低（红色）
        visits_text = "访问量: 个位数"
        bbox = draw.textbbox((0, 0), visits_text, font=small_font)
        visits_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        draw.text((visits_x, icon_y + icon_size + 40), visits_text, 
                 font=small_font, fill=(255, 100, 100, 255))
        
        # 三个标签动画
        labels = ["没流量", "没排名", "没询盘"]
        label_colors = [(255, 80, 80), (255, 120, 80), (255, 160, 80)]
        
        for i, (label, color) in enumerate(zip(labels, label_colors)):
            progress = min(1.0, max(0, (t - i * 0.3) * 2))
            if progress > 0:
                label_y = card_y + card_h + 80 + i * 100
                label_x = WIDTH // 2 - 200
                
                # 标签卡片
                label_w = 400
                label_h = 70
                alpha = int(progress * 255)
                draw.rectangle([label_x, label_y, label_x + label_w, label_y + label_h],
                             fill=(40, 45, 60, alpha), outline=color + (alpha,), width=3)
                
                bbox = draw.textbbox((0, 0), label, font=label_font)
                text_x = label_x + (label_w - (bbox[2] - bbox[0])) // 2
                text_y = label_y + (label_h - (bbox[3] - bbox[1])) // 2
                draw.text((text_x, text_y), label, font=label_font, fill=color + (alpha,))
        
        # 底部字幕
        caption = "有网站，不等于有客户"
        bbox = draw.textbbox((0, 0), caption, font=caption_font)
        caption_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        draw.text((caption_x, HEIGHT - 180), caption, 
                 font=caption_font, fill=(255, 255, 100, 255))
        
        return np.array(img_rgba.convert('RGB'))
    
    return VideoClip(make_frame, duration=duration)


def create_scene_amplify(duration):
    """场景2: 放大问题 (5-11s) - 搜索结果页面滚动"""
    def make_frame(t):
        img = create_gradient_bg((15, 20, 35), (25, 30, 45))
        img = draw_grid_bg(img, spacing=100, alpha=30)
        img_rgba = img.convert('RGBA')
        draw = ImageDraw.Draw(img_rgba)
        
        try:
            title_font = ImageFont.truetype(CJK_FONT_PATH, 48)
            search_font = ImageFont.truetype(CJK_FONT_PATH, 36)
            caption_font = ImageFont.truetype(CJK_FONT_PATH, 54)
        except:
            title_font = search_font = caption_font = ImageFont.load_default()
        
        # 搜索框
        search_w, search_h = 900, 100
        search_x = (WIDTH - search_w) // 2
        search_y = 150
        
        draw.rectangle([search_x, search_y, search_x + search_w, search_y + search_h],
                      fill=(30, 35, 50, 255), outline=(120, 130, 160, 255), width=4)
        draw.text((search_x + 30, search_y + 30), "搜索: 工业品供应商", 
                 font=search_font, fill=(200, 200, 200, 255))
        
        # 滚动搜索结果
        scroll_offset = int(t * 120) % 600
        
        for i in range(8):
            result_y = 320 + i * 200 - scroll_offset
            if -100 < result_y < HEIGHT + 100:
                result_x = 80
                result_w = WIDTH - 160
                result_h = 180
                
                # 结果卡片
                draw.rectangle([result_x, result_y, result_x + result_w, result_y + result_h],
                             fill=(30, 35, 50, 240), outline=(80, 90, 110, 255), width=2)
                
                draw.text((result_x + 30, result_y + 20), 
                         f"竞争对手网站 {i+1}",
                         font=title_font, fill=(140, 160, 220, 255))
                draw.text((result_x + 30, result_y + 80), 
                         "产品描述和公司介绍...",
                         font=search_font, fill=(160, 160, 170, 255))
                draw.text((result_x + 30, result_y + 130), 
                         "www.competitor-site.com",
                         font=search_font, fill=(100, 200, 150, 255))
        
        # 底部字幕
        caption = "找不到你，客户就会选择同行"
        bbox = draw.textbbox((0, 0), caption, font=caption_font)
        caption_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        
        # 字幕背景
        caption_bg_y = HEIGHT - 240
        draw.rectangle([0, caption_bg_y, WIDTH, HEIGHT],
                      fill=(10, 15, 25, 200))
        
        draw.text((caption_x, HEIGHT - 170), caption, 
                 font=caption_font, fill=(255, 180, 80, 255))
        
        return np.array(img_rgba.convert('RGB'))
    
    return VideoClip(make_frame, duration=duration)


def create_scene_solution(duration):
    """场景3: 解决方案 (11-18s) - 五个模块 + Google SEO点亮"""
    def make_frame(t):
        img = create_gradient_bg((10, 20, 40), (20, 30, 50))
        img = draw_grid_bg(img, spacing=90, alpha=35)
        img_rgba = img.convert('RGBA')
        draw = ImageDraw.Draw(img_rgba)
        
        try:
            title_font = ImageFont.truetype(CJK_FONT_PATH, 64)
            module_font = ImageFont.truetype(CJK_FONT_PATH, 48)
            caption_font = ImageFont.truetype(CJK_FONT_PATH, 52)
        except:
            title_font = module_font = caption_font = ImageFont.load_default()
        
        # 标题
        title = "一站式推广服务"
        bbox = draw.textbbox((0, 0), title, font=title_font)
        title_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        draw.text((title_x, 180), title, font=title_font, fill=(255, 255, 255, 255))
        
        # 五个模块
        modules = ["市场分析", "关键词布局", "Google SEO", "广告投放", "询盘转化"]
        module_colors = [
            (80, 150, 255),
            (100, 180, 255),
            (120, 200, 255),
            (140, 220, 255),
            (160, 240, 255)
        ]
        
        for i, (module, color) in enumerate(zip(modules, module_colors)):
            # 逐个点亮动画
            light_progress = min(1.0, max(0, (t - i * 0.4) * 3))
            
            if light_progress > 0:
                module_y = 400 + i * 220
                module_x = 140
                module_w = WIDTH - 280
                module_h = 180
                
                alpha = int(light_progress * 255)
                glow_alpha = int(light_progress * 120)
                
                # 光晕效果
                for j in range(10, 0, -1):
                    glow_color = color + (int(glow_alpha * (1 - j / 10)),)
                    draw.rectangle([module_x - j, module_y - j, 
                                  module_x + module_w + j, module_y + module_h + j],
                                 outline=glow_color, width=2)
                
                # 模块卡片
                card_color = tuple(int(c * light_progress) for c in color)
                draw.rectangle([module_x, module_y, module_x + module_w, module_y + module_h],
                             fill=(25, 35, 55, alpha), outline=card_color + (alpha,), width=4)
                
                # 模块文字
                bbox = draw.textbbox((0, 0), module, font=module_font)
                text_x = module_x + (module_w - (bbox[2] - bbox[0])) // 2
                text_y = module_y + (module_h - (bbox[3] - bbox[1])) // 2
                draw.text((text_x, text_y), module, font=module_font, fill=(255, 255, 255, alpha))
        
        # 底部字幕
        caption = "外贸独立站一站式推广"
        bbox = draw.textbbox((0, 0), caption, font=caption_font)
        caption_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        draw.text((caption_x, HEIGHT - 160), caption, 
                 font=caption_font, fill=(100, 255, 200, 255))
        
        return np.array(img_rgba.convert('RGB'))
    
    return VideoClip(make_frame, duration=duration)


def create_scene_process(duration):
    """场景4: 流程 (18-29s) - 四步流程可视化"""
    def make_frame(t):
        img = create_gradient_bg((15, 20, 35), (25, 30, 50))
        img = draw_grid_bg(img, spacing=100, alpha=30)
        img_rgba = img.convert('RGBA')
        draw = ImageDraw.Draw(img_rgba)
        
        try:
            step_font = ImageFont.truetype(CJK_FONT_PATH, 54)
            num_font = ImageFont.truetype(CJK_FONT_PATH, 72)
        except:
            step_font = num_font = ImageFont.load_default()
        
        # 四个步骤
        steps = ["搜索曝光", "精准访问", "建立信任", "获取询盘"]
        step_times = [(0, 2.5), (2.5, 5.5), (5.5, 8.5), (8.5, 11)]
        
        # 确定当前步骤
        current_step = 0
        for i, (start, end) in enumerate(step_times):
            if start <= t < end:
                current_step = i
                break
        
        # 绘制所有步骤
        for i, step in enumerate(steps):
            step_y = 400 + i * 320
            cx = WIDTH // 2
            
            # 判断状态
            if i < current_step:
                # 已完成
                color = (80, 200, 150)
                alpha = 255
            elif i == current_step:
                # 当前步骤（高亮）
                color = (100, 200, 255)
                alpha = 255
                # 脉冲效果
                pulse = 1.0 + 0.2 * math.sin(t * 6)
            else:
                # 未开始
                color = (60, 60, 80)
                alpha = 150
                pulse = 1.0
            
            # 绘制圆圈
            if i == current_step:
                radius = int(80 * pulse)
            else:
                radius = 80
            
            # 圆圈背景
            draw.ellipse([cx - radius, step_y - radius, cx + radius, step_y + radius],
                        fill=(30, 40, 60, alpha), outline=color + (alpha,), width=6)
            
            # 步骤编号
            num_text = str(i + 1)
            bbox = draw.textbbox((0, 0), num_text, font=num_font)
            num_x = cx - (bbox[2] - bbox[0]) // 2
            num_y = step_y - (bbox[3] - bbox[1]) // 2
            draw.text((num_x, num_y), num_text, font=num_font, fill=(255, 255, 255, alpha))
            
            # 步骤名称
            bbox = draw.textbbox((0, 0), step, font=step_font)
            step_x = cx - (bbox[2] - bbox[0]) // 2
            step_name_y = step_y + 110
            draw.text((step_x, step_name_y), step, font=step_font, fill=(255, 255, 255, alpha))
            
            # 连接线
            if i < len(steps) - 1:
                line_color = color if i < current_step else (60, 60, 80)
                draw.line([cx, step_y + radius + 10, cx, step_y + radius + 110],
                         fill=line_color + (alpha,), width=4)
        
        return np.array(img_rgba.convert('RGB'))
    
    return VideoClip(make_frame, duration=duration)


def create_scene_value(duration):
    """场景5: 价值 (29-38s) - 定性仪表盘，仅趋势线无数字"""
    def make_frame(t):
        img = create_gradient_bg((10, 15, 30), (20, 30, 50))
        img = draw_grid_bg(img, spacing=80, alpha=40)
        img_rgba = img.convert('RGBA')
        draw = ImageDraw.Draw(img_rgba)
        
        try:
            title_font = ImageFont.truetype(CJK_FONT_PATH, 60)
            label_font = ImageFont.truetype(CJK_FONT_PATH, 44)
            caption_font = ImageFont.truetype(CJK_FONT_PATH, 50)
        except:
            title_font = label_font = caption_font = ImageFont.load_default()
        
        # 标题
        title = "数据监控"
        bbox = draw.textbbox((0, 0), title, font=title_font)
        title_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        draw.text((title_x, 160), title, font=title_font, fill=(255, 255, 255, 255))
        
        # 四个指标卡片（2x2布局）
        labels = ["访问量", "排名", "询盘", "转化"]
        colors = [
            (100, 200, 150),
            (120, 150, 255),
            (255, 180, 100),
            (200, 100, 255)
        ]
        
        progress = min(1.0, t / duration)
        
        for i, (label, color) in enumerate(zip(labels, colors)):
            row = i // 2
            col = i % 2
            
            card_x = 90 + col * 500
            card_y = 350 + row * 480
            card_w = 420
            card_h = 400
            
            # 卡片背景
            draw_glow_card(draw, card_x, card_y, card_w, card_h, color, glow_size=6)
            
            # 标签
            draw.text((card_x + 30, card_y + 30), label, font=label_font, fill=(220, 220, 220, 255))
            
            # 趋势线（只显示上升趋势，不显示具体数值）
            chart_y_base = card_y + card_h - 50
            points = []
            
            for j in range(12):
                chart_x = card_x + 30 + j * 32
                # 上升趋势曲线
                trend = 0.2 + 0.8 * (j / 11) * progress + 0.1 * math.sin(j * 0.5)
                chart_y = chart_y_base - int(200 * trend)
                points.append((chart_x, chart_y))
            
            # 绘制趋势线
            if len(points) > 1:
                for k in range(len(points) - 1):
                    draw.line([points[k], points[k + 1]], fill=color + (255,), width=4)
            
            # 绘制数据点
            for point in points:
                draw.ellipse([point[0] - 6, point[1] - 6, point[0] + 6, point[1] + 6],
                           fill=color + (255,))
        
        # 底部字幕
        caption = "用数据持续优化推广效果"
        bbox = draw.textbbox((0, 0), caption, font=caption_font)
        caption_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        
        # 字幕背景
        draw.rectangle([0, HEIGHT - 220, WIDTH, HEIGHT],
                      fill=(10, 15, 25, 200))
        draw.text((caption_x, HEIGHT - 150), caption, 
                 font=caption_font, fill=(150, 255, 200, 255))
        
        return np.array(img_rgba.convert('RGB'))
    
    return VideoClip(make_frame, duration=duration)


def create_scene_cta(duration):
    """场景6: CTA (38-45s) - 品牌展示 + 两个CTA按钮"""
    def make_frame(t):
        img = create_gradient_bg((10, 20, 40), (15, 25, 45))
        img = draw_grid_bg(img, spacing=100, alpha=35)
        img_rgba = img.convert('RGBA')
        draw = ImageDraw.Draw(img_rgba)
        
        try:
            brand_font = ImageFont.truetype(CJK_FONT_PATH, 88)
            caption_font = ImageFont.truetype(CJK_FONT_PATH, 48)
            button_font = ImageFont.truetype(CJK_FONT_PATH, 50)
        except:
            brand_font = caption_font = button_font = ImageFont.load_default()
        
        # 品牌名称
        brand = "码农老郑工作室"
        bbox = draw.textbbox((0, 0), brand, font=brand_font)
        brand_x = (WIDTH - (bbox[2] - bbox[0])) // 2
        
        # 品牌背景光晕
        glow_y = 550
        for i in range(20, 0, -1):
            alpha = int(80 * (1 - i / 20))
            draw.rectangle([brand_x - 50 - i, glow_y - i, 
                          brand_x + (bbox[2] - bbox[0]) + 50 + i, glow_y + 150 + i],
                         outline=(100, 200, 255, alpha), width=2)
        
        draw.text((brand_x, 600), brand, font=brand_font, fill=(100, 200, 255, 255))
        
        # 主字幕（两行）
        caption1 = "让独立站真正成为你的"
        caption2 = "海外获客渠道"
        
        bbox1 = draw.textbbox((0, 0), caption1, font=caption_font)
        bbox2 = draw.textbbox((0, 0), caption2, font=caption_font)
        
        caption1_x = (WIDTH - (bbox1[2] - bbox1[0])) // 2
        caption2_x = (WIDTH - (bbox2[2] - bbox2[0])) // 2
        
        draw.text((caption1_x, 800), caption1, font=caption_font, fill=(255, 255, 255, 255))
        draw.text((caption2_x, 870), caption2, font=caption_font, fill=(255, 255, 255, 255))
        
        # 两个CTA按钮
        buttons = ["免费诊断网站", "获取推广方案"]
        button_colors = [(100, 180, 255), (255, 150, 80)]
        
        for i, (btn_text, btn_color) in enumerate(zip(buttons, button_colors)):
            btn_y = 1100 + i * 220
            btn_x = 140
            btn_w = WIDTH - 280
            btn_h = 160
            
            # 按钮光晕
            for j in range(12, 0, -1):
                alpha = int(120 * (1 - j / 12))
                draw.rectangle([btn_x - j, btn_y - j, btn_x + btn_w + j, btn_y + btn_h + j],
                             outline=btn_color + (alpha,), width=2)
            
            # 按钮主体
            draw.rectangle([btn_x, btn_y, btn_x + btn_w, btn_y + btn_h],
                         fill=btn_color + (255,), outline=(255, 255, 255, 255), width=4)
            
            # 按钮文字
            bbox = draw.textbbox((0, 0), btn_text, font=button_font)
            text_x = btn_x + (btn_w - (bbox[2] - bbox[0])) // 2
            text_y = btn_y + (btn_h - (bbox[3] - bbox[1])) // 2
            draw.text((text_x, text_y), btn_text, font=button_font, fill=(255, 255, 255, 255))
        
        return np.array(img_rgba.convert('RGB'))
    
    return VideoClip(make_frame, duration=duration)


def generate_video():
    """生成完整视频"""
    print("开始生成高质量视频...")
    
    # 检查加速音频
    audio_file = "voiceover_fast.mp3" if os.path.exists("voiceover_fast.mp3") else "voiceover.mp3"
    
    if os.path.exists(audio_file):
        audio = AudioFileClip(audio_file)
        target_duration = audio.duration
        audio.close()
        print(f"音频时长: {target_duration:.1f}s")
    else:
        target_duration = 45.0
    
    # 按比例调整场景时长
    ratio = target_duration / 45.0
    scene_durations = [
        5 * ratio,   # 场景1
        6 * ratio,   # 场景2
        7 * ratio,   # 场景3
        11 * ratio,  # 场景4
        9 * ratio,   # 场景5
        7 * ratio    # 场景6
    ]
    
    # 创建场景
    print("生成场景1: 痛点...")
    scene1 = create_scene_pain(scene_durations[0])
    
    print("生成场景2: 放大问题...")
    scene2 = create_scene_amplify(scene_durations[1])
    
    print("生成场景3: 解决方案...")
    scene3 = create_scene_solution(scene_durations[2])
    
    print("生成场景4: 流程...")
    scene4 = create_scene_process(scene_durations[3])
    
    print("生成场景5: 价值...")
    scene5 = create_scene_value(scene_durations[4])
    
    print("生成场景6: CTA...")
    scene6 = create_scene_cta(scene_durations[5])
    
    # 合并
    print("合并场景...")
    final_video = concatenate_videoclips([scene1, scene2, scene3, scene4, scene5, scene6])
    
    # 添加音频
    if os.path.exists(audio_file):
        print(f"添加配音 ({audio_file})...")
        audio = AudioFileClip(audio_file)
        final_video = final_video.set_audio(audio)
    
    # 输出
    output_file = "b2b_promo_vertical.mp4"
    print(f"渲染视频到 {output_file}...")
    
    final_video.write_videofile(
        output_file,
        fps=FPS,
        codec='libx264',
        audio_codec='aac',
        preset='medium',
        bitrate='5000k'  # 提高码率
    )
    
    print(f"\n✅ 视频生成完成!")
    print(f"   文件: {output_file}")
    print(f"   时长: {final_video.duration:.1f}s")
    
    final_video.close()


def main():
    """主函数"""
    print("=" * 60)
    print("码农老郑工作室 - B2B外贸独立站推广视频生成器 V2")
    print("=" * 60)
    
    # 生成视频（音频已存在）
    generate_video()
    
    print("\n" + "=" * 60)
    print("全部完成! 🎉")
    print("=" * 60)


if __name__ == "__main__":
    main()
