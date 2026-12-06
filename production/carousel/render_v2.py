import sys, json
sys.path.insert(0, '/home/claude/sehtek-publisher/production')
import brand
from text_render import font, visual, wrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1350
PINK, ROSE, SUGAR, INK = brand.DUSTY_PINK, brand.DEEP_ROSE, brand.SUGAR, (91, 44, 56)
BLUSH = (246, 228, 226)
EMF = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
LOGO = Image.open(brand.LOGO).convert('RGBA')
AR = '٠١٢٣٤٥٦٧٨٩'
def ar(n): return ''.join(AR[int(c)] for c in str(n))
def emoji(ch, size):
    im = Image.new('RGBA', (160, 140), (0,0,0,0)); ImageDraw.Draw(im).text((0,0), ch, font=EMF, embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((round(im.width*size/im.height), size), Image.LANCZOS)
def shadow(img, box, r, off=10, blur=24, alpha=40):
    sh = Image.new('RGBA', img.size, (0,0,0,0))
    ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1]+off, box[2], box[3]+off), r, fill=(120,70,80,alpha))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
def text(d, s, f, x_right, y, fill, maxw, gap=1.4, align='right', cx=None):
    for i, line in enumerate(wrap(s, f, maxw)):
        v = visual(line, f); bb = d.textbbox((0,0), v, font=f); w = bb[2]-bb[0]
        x = (cx - w//2) if align == 'center' else x_right - w
        d.text((x - bb[0], y + int(i*f.size*gap)), v, font=f, fill=fill)
    return y + int(len(wrap(s, f, maxw))*f.size*gap)
def base(dark=False):
    img = Image.new('RGBA', (W, H), (*(PINK if dark else SUGAR), 255)); d = ImageDraw.Draw(img)
    c = (226, 190, 190, 255) if dark else (*BLUSH, 255)
    d.ellipse((-260, H-420, 340, H+180), fill=c); d.ellipse((W-300, -240, W+220, 260), fill=c)
    return img
def header(img, i, n, dark=False):
    d = ImageDraw.Draw(img)
    lg = LOGO.copy(); lg.thumbnail((74, 74), Image.LANCZOS)
    d.ellipse((W-150, 46, W-56, 140), fill=(255,255,255,255)); img.alpha_composite(lg, (W-103-lg.width//2, 93-lg.height//2))
    f = font(brand.FONT_BOLD, 34); t = visual(brand.BRAND_NAME, f); bb = d.textbbox((0,0), t, font=f)
    d.text((W-170-(bb[2]-bb[0])-bb[0], 93-(bb[1]+bb[3])//2), t, font=f, fill=(255,255,255) if dark else ROSE)
    f2 = font(brand.FONT_BOLD, 30); s = f'{ar(n)} / {ar(i)}'; bb = d.textbbox((0,0), s, font=f2)
    d.rounded_rectangle((56, 68, 56+bb[2]-bb[0]+44, 120), 26, fill=(255,255,255,230) if not dark else (255,255,255,255))
    d.text((78-bb[0], 94-(bb[1]+bb[3])//2), s, font=f2, fill=ROSE)
def pill(d, s, cx, cy, size, fill, color):
    f = font(brand.FONT_BOLD, size); v = visual(s, f); bb = d.textbbox((0,0), v, font=f); w = bb[2]-bb[0]
    d.rounded_rectangle((cx-w//2-34, cy-size, cx+w//2+34, cy+size), size, fill=fill)
    d.text((cx-w//2-bb[0], cy-(bb[1]+bb[3])//2), v, font=f, fill=color)
def cover(sl, n):
    img = base(); d = ImageDraw.Draw(img); header(img, 1, n)
    d.ellipse((W//2-230, 230, W//2+230, 690), fill=(*BLUSH, 255)); d.ellipse((W//2-190, 270, W//2+190, 650), fill=(255,255,255,255))
    e = emoji(sl.get('emoji','📌'), 240); img.alpha_composite(e, (W//2-e.width//2, 460-e.height//2))
    y = text(d, sl['title'], font(brand.FONT_BOLD, 84), 0, 750, INK, 900, gap=1.3, align='center', cx=W//2)
    y = text(d, sl.get('subtitle',''), font(brand.FONT_REGULAR, 44), 0, y+20, ROSE, 860, align='center', cx=W//2)
    pill(d, 'احفظيها 📌'.replace(' 📌',''), W//2, 1215, 40, (*ROSE,255), (255,255,255))
    f = font(brand.FONT_BOLD, 34); v = visual('اسحبي', f); d.text((92, 1194), v, font=f, fill=ROSE); d.polygon([(40,1215),(64,1197),(64,1233)], fill=ROSE); d.rectangle((62,1211,82,1219), fill=ROSE)
    return img
def point(sl, i, n, src=None):
    img = base(); d = ImageDraw.Draw(img); header(img, i, n)
    # big emoji tile
    shadow(img, (W//2-220, 220, W//2+220, 660), 70)
    d.rounded_rectangle((W//2-220, 220, W//2+220, 660), 70, fill=(255,255,255,255))
    e = emoji(sl.get('emoji','✨'), 260); img.alpha_composite(e, (W//2-e.width//2, 440-e.height//2))
    if sl.get('number'):
        d.ellipse((W//2+150, 190, W//2+270, 310), fill=(*ROSE,255))
        f = font(brand.FONT_BOLD, 60); s = ar(sl['number']); bb = d.textbbox((0,0), s, font=f)
        d.text((W//2+210-(bb[2]-bb[0])//2-bb[0], 250-(bb[1]+bb[3])//2), s, font=f, fill=(255,255,255))
    # title banner
    ft = font(brand.FONT_BOLD, 66); lines = wrap(sl['title'], ft, 860); bh = int(len(lines)*66*1.3)+60
    T = 730
    shadow(img, (80, T, W-80, T+bh), 40, alpha=30)
    d.rounded_rectangle((80, T, W-80, T+bh), 40, fill=(*PINK,255))
    text(d, sl['title'], ft, 0, T+40, (255,255,255), 860, gap=1.3, align='center', cx=W//2)
    # body card
    fb = font(brand.FONT_REGULAR, 52); bl = wrap(sl['body'], fb, 820); y0 = T+bh+44; ch = int(len(bl)*52*1.55)+90
    shadow(img, (80, y0, W-80, y0+ch), 40, alpha=25)
    d.rounded_rectangle((80, y0, W-80, y0+ch), 40, fill=(255,255,255,255))
    text(d, sl['body'], fb, 0, y0+48, INK, 820, gap=1.55, align='center', cx=W//2)
    if src:
        f = font(brand.FONT_REGULAR, 26); v = visual('المصدر: '+src, f); d.text((80, H-70), v, font=f, fill=ROSE)
    return img
def final(sl, i, n):
    img = base(dark=True); d = ImageDraw.Draw(img); header(img, i, n, dark=True)
    d.ellipse((W//2-170, 260, W//2+170, 600), fill=(255,255,255,255))
    lg = LOGO.copy(); lg.thumbnail((250, 250), Image.LANCZOS); img.alpha_composite(lg, (W//2-lg.width//2, 430-lg.height//2))
    y = text(d, sl['title'], font(brand.FONT_BOLD, 70), 0, 680, (255,255,255), 880, gap=1.35, align='center', cx=W//2)
    pill(d, 'احفظي • شاركي • اكتبيلنا', W//2, y+110, 38, (255,255,255,255), ROSE)
    f = font(brand.FONT_BOLD, 40); v = visual('@sehtek.ahamm', f); bb = d.textbbox((0,0), v, font=f)
    d.text((W//2-(bb[2]-bb[0])//2-bb[0], H-180), v, font=f, fill=(255,255,255))
    f = font(brand.FONT_REGULAR, 26); v = visual('محتوى تثقيفي لا يغني عن استشارة الطبيب', f); bb = d.textbbox((0,0), v, font=f)
    d.text((W//2-(bb[2]-bb[0])//2-bb[0], H-110), v, font=f, fill=(255,255,255))
    return img
def render(job, out):
    import os; os.makedirs(out, exist_ok=True)
    sl = job['slides']; n = len(sl); last_point = max(i for i,s in enumerate(sl) if s['kind']=='point')
    for i, s in enumerate(sl, 1):
        im = cover(s, n) if s['kind']=='cover' else final(s, i, n) if s['kind']=='final' else point(s, i, n, job.get('source_short') if i-1==last_point else None)
        im.convert('RGB').save(f'{out}/{i:02d}.jpg', quality=93)
if __name__ == '__main__':
    render(json.load(open(sys.argv[1])), sys.argv[2])
