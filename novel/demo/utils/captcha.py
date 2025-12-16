import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter


# 设置验证码图片的尺寸、字符数量、字体文件路径及字体大小
def check_code(width=120, height=30, char_length=5, font_file='Dunhuang.ttf', font_size=28):
    code = []
    img = Image.new(mode='RGB', size=(width, height), color=(255, 255, 255))  # 创建白色背景的RGB图像
    draw = ImageDraw.Draw(img, mode='RGB')  # 创建绘图对象，用于后续绘制操作。

    def random_char():
        """
        生成随机字母
        :return:
        """
        return chr(random.randint(65, 90))  # ASCII码65-90对应大写字母A-Z

    def random_color():
        """
        生成随机颜色 颜色分量范围不同（R:0-255，G:10-255，B:64-255），避免生成过暗或过浅的颜色。
        :return:
        """
        return (random.randint(0, 255), random.randint(10, 255), random.randint(64, 255))

    # 写文字 在画布上绘制随机字母
    font = ImageFont.truetype(font_file, font_size)  # 加载指定字体文件
    for i in range(char_length):
        char = random_char()
        code.append(char)
        h = random.randint(0, 4)  # 每个字符水平均匀分布，垂直位置随机偏移0-4像素。
        draw.text([i * width / char_length, h], char, font=font, fill=random_color())  # 字符水平间距24像素

    # 写干扰点 （在随机位置绘制40个单像素点）
    for i in range(40):
        draw.point([random.randint(0, width), random.randint(0, height)], fill=random_color())

    # 写干扰圆圈
    for i in range(40):
        draw.point([random.randint(0, width), random.randint(0, height)], fill=random_color())
        x = random.randint(0, width)
        y = random.randint(0, height)
        draw.arc((x, y, x + 4, y + 4), 0, 90, fill=random_color())  

    # 画干扰线 （绘制5条随机方向的线段）
    for i in range(5):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = random.randint(0, width)
        y2 = random.randint(0, height)
        draw.line((x1, y1, x2, y2), fill=random_color())

    img = img.filter(ImageFilter.EDGE_ENHANCE_MORE)  # EDGE_ENHANCE_MORE滤镜，增强图像中边缘的对比度，使文字和线条看起来更清晰锐利
    return img, ''.join(code)

