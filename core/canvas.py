from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import hashlib
import os
from typing import Dict, List, Tuple

class DynamicCanvas:
    def __init__(self):
        self.font_cache = {}
        
    def _get_font(self, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
        font_key = f"{size}-{bold}"
        if font_key not in self.font_cache:
            font_path = self._find_font()
            try:
                if font_path:
                    self.font_cache[font_key] = ImageFont.truetype(font_path, size)
                else:
                    self.font_cache[font_key] = ImageFont.load_default()
            except Exception:
                self.font_cache[font_key] = ImageFont.load_default()
        return self.font_cache[font_key]
    
    def _find_font(self) -> str:
        font_paths = [
            "arial.ttf",
            "Arial.ttf",
            os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "arial.ttf"),
            "/Library/Fonts/Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
        for path in font_paths:
            if os.path.exists(path):
                return path
        return ""
    
    def _wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        lines = []
        current_line = []
        current_width = 0
        
        for char in text:
            char_width = font.getlength(char)
            if current_width + char_width <= max_width:
                current_line.append(char)
                current_width += char_width
            else:
                if current_line:
                    lines.append(''.join(current_line))
                current_line = [char]
                current_width = char_width
        
        if current_line:
            lines.append(''.join(current_line))
        
        return lines if lines else ['']
    
    def _calculate_y_offset(self, current_y: int, line_height: int, margin: int = 10) -> int:
        return current_y + line_height + margin
    
    def _generate_hash_stamp(self, data: str) -> str:
        return hashlib.md5(data.encode()).hexdigest()[:12].upper()
    
    def render_shadow_card(self, trust_data: Dict) -> Tuple[BytesIO, str]:
        width = 400
        bg_color = (255, 255, 255)
        primary_color = (26, 26, 26)
        accent_color = (180, 83, 9)
        secondary_color = (102, 102, 102)
        light_color = (245, 245, 245)
        
        title_font = self._get_font(24, bold=True)
        subtitle_font = self._get_font(14)
        price_font = self._get_font(28, bold=True)
        normal_font = self._get_font(12)
        small_font = self._get_font(11)
        tiny_font = self._get_font(9)
        
        y = 20
        
        draw_items = []
        
        draw_items.append(('text', (20, y), trust_data["entity"]["brand"], subtitle_font, secondary_color))
        y = self._calculate_y_offset(y, subtitle_font.size)
        
        draw_items.append(('text', (20, y), trust_data["entity"]["product"], title_font, primary_color))
        y = self._calculate_y_offset(y, title_font.size)
        
        draw_items.append(('text', (20, y), trust_data["entity"]["tagline"], subtitle_font, secondary_color))
        y = self._calculate_y_offset(y, subtitle_font.size, 15)
        
        price_str = f"¥{trust_data['entity']['current_price']}"
        original_price = f"¥{trust_data['entity']['original_price']}"
        
        price_width = title_font.getlength(price_str)
        draw_items.append(('text', (20, y), price_str, price_font, accent_color))
        
        original_width = normal_font.getlength(original_price)
        draw_items.append(('text', (20 + price_width + 10, y + 4), original_price, normal_font, secondary_color))
        draw_items.append(('line', [(20 + price_width + 10, y + 4), (20 + price_width + 10 + original_width, y + 4)], secondary_color, 1))
        draw_items.append(('text', (20 + price_width + 10 + original_width + 10, y + 4), trust_data["entity"]["discount"], small_font, (255, 0, 0)))
        y = self._calculate_y_offset(y, price_font.size, 15)
        
        stats = [
            f"🔥 {trust_data['entity']['sales']:,} 已售",
            f"⭐ {trust_data['entity']['rating']} 好评",
            f"💬 {trust_data['entity']['reviews']:,} 评价"
        ]
        for stat in stats:
            draw_items.append(('text', (20, y), stat, small_font, secondary_color))
            y = self._calculate_y_offset(y, small_font.size, 5)
        y += 10
        
        draw_items.append(('rect', [(15, y), (width - 15, y + 2)], light_color))
        y += 15
        
        draw_items.append(('text', (20, y), "🛡️ 服务保障", self._get_font(13), primary_color))
        y = self._calculate_y_offset(y, 13, 8)
        
        service_x = 20
        service_y = y
        service_box_size = 85
        service_gap = 15
        
        for i, service in enumerate(trust_data["services"]):
            box_x = service_x + (i % 2) * (service_box_size + service_gap)
            if i % 2 == 0 and i > 0:
                service_y = self._calculate_y_offset(service_y, 45, 5)
                box_x = service_x
            
            draw_items.append(('box', (box_x, service_y), (service_box_size, 45), light_color))
            draw_items.append(('text', (box_x + 5, service_y + 5), service["icon"], self._get_font(16), primary_color))
            draw_items.append(('text', (box_x + 5, service_y + 22), service["type"], small_font, primary_color))
            draw_items.append(('text', (box_x + 5, service_y + 34), service["desc"], tiny_font, secondary_color))
        
        y = service_y + 55
        
        draw_items.append(('rect', [(15, y), (width - 15, y + 2)], light_color))
        y += 15
        
        draw_items.append(('text', (20, y), "🎁 限时赠品", self._get_font(13), primary_color))
        y = self._calculate_y_offset(y, 13, 8)
        
        for gift in trust_data["gifts"]:
            gift_text = f"• {gift['name']} ({gift['value']})"
            draw_items.append(('text', (20, y), gift_text, normal_font, primary_color))
            y = self._calculate_y_offset(y, normal_font.size, 3)
        y += 10
        
        draw_items.append(('rect', [(15, y), (width - 15, y + 2)], light_color))
        y += 15
        
        draw_items.append(('text', (20, y), "💡 温馨提示", self._get_font(13), primary_color))
        y = self._calculate_y_offset(y, 13, 8)
        
        for tip in trust_data["tips"]:
            wrapped_lines = self._wrap_text(tip, small_font, width - 60)
            for line in wrapped_lines:
                draw_items.append(('text', (20, y), f"• {line}", small_font, secondary_color))
                y = self._calculate_y_offset(y, small_font.size, 2)
        y += 15
        
        hash_stamp = self._generate_hash_stamp(str(trust_data))
        draw_items.append(('text', (width - 140, y), f"验证码: {hash_stamp}", tiny_font, (180, 180, 180)))
        y += 25
        
        img = Image.new('RGB', (width, y), bg_color)
        draw = ImageDraw.Draw(img)
        
        for item in draw_items:
            if item[0] == 'text':
                _, pos, text, font, color = item
                draw.text(pos, text, font=font, fill=color)
            elif item[0] == 'line':
                _, coords, color, width = item
                draw.line(coords, fill=color, width=width)
            elif item[0] == 'rect':
                _, coords, color = item
                draw.rectangle(coords, fill=color)
            elif item[0] == 'box':
                _, pos, size, color = item
                box_img = Image.new('RGB', size, color)
                img.paste(box_img, pos)
        
        buffer = BytesIO()
        img.save(buffer, format='JPEG', quality=90)
        buffer.seek(0)
        
        return buffer, hash_stamp