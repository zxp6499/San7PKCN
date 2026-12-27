# -*- coding: utf-8 -*-
"""
San7Kbd 图标生成器（仓库 tools/ 版：读取 tools/san7_original.ico，输出 ../San7Kbd.ico）
底图：San7WPK.exe 内原图标（256/48/32/16）
叠加：左下角红色印章（金边 + 米白「简」），位置避开人物主体与主标题
输出：San7Kbd.ico（16/24/32/48/64/128/256 多尺寸）、preview_sizes.png
"""
import io, os, struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG_ICO = os.path.join(HERE, "san7_original.ico")
OUT_ICO = os.path.join(HERE, "..", "San7Kbd.ico")

FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"   # 微软雅黑 Bold：小尺寸下「简」笔画仍清晰
FONT_SIMHEI = r"C:\Windows\Fonts\simhei.ttf"

RED_TOP, RED_BOT = (226, 34, 30), (150, 14, 18)
GOLD = (247, 208, 122)
CREAM = (255, 246, 226)


def load_orig():
    data = open(ORIG_ICO, "rb").read()
    _, _, n = struct.unpack_from("<HHH", data, 0)
    out = {}
    for i in range(n):
        w, h, cc, rsv, pl, bc, size, off = struct.unpack_from("<BBBBHHII", data, 6 + 16 * i)
        blob = data[off:off + size]
        if blob[:8] == b"\x89PNG\r\n\x1a\n":
            im = Image.open(io.BytesIO(blob)).convert("RGBA")
        else:
            ico = struct.pack("<HHH", 0, 1, 1) + struct.pack("<BBBBHHII", w, h, cc, rsv, pl, bc, len(blob), 22) + blob
            im = Image.open(io.BytesIO(ico)).convert("RGBA")
        out[256 if w == 0 else w] = im
    return out


def seal_big(size, ss=3):
    """大尺寸（128/256）印章：渐变红底 + 金边 + 内细线 + 柔和阴影"""
    S = size * ss
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    r = max(1, int(round(S * 0.20)))
    bw = max(1, int(round(S * 0.075)))
    # 阴影
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([0, 0, S - 1, S - 1], radius=r, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(max(1, S * 0.05)))
    img.alpha_composite(sh, (0, int(S * 0.045)))
    # 渐变红底
    grad = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(S):
        t = y / (S - 1)
        grad.putpixel  # noqa
        gd.line([(0, y), (S, y)], fill=tuple(int(RED_TOP[i] + (RED_BOT[i] - RED_TOP[i]) * t) for i in range(3)) + (255,))
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=r, fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=r, outline=GOLD + (255,), width=bw)
    m = bw + max(1, S // 14)
    d.rounded_rectangle([m, m, S - 1 - m, S - 1 - m], radius=max(1, r - m), outline=(255, 240, 210, 90), width=max(1, bw // 2))
    font = ImageFont.truetype(FONT_SIMHEI, int(S * 0.62))
    txt = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    td = ImageDraw.Draw(txt)
    bb = td.textbbox((0, 0), "简", font=font)
    gw, gh = bb[2] - bb[0], bb[3] - bb[1]
    td.text(((S - gw) // 2 - bb[0], (S - gh) // 2 - bb[1] - int(S * 0.01)), "简", font=font, fill=CREAM + (255,))
    img.alpha_composite(txt)
    return img.resize((size, size), Image.LANCZOS)


def seal_small(bs, fs, ss=4, r=0.16, border=True):
    """小尺寸（16..64）印章：角标底超采样抗锯齿 + 字形按 1x 带 hinting 渲染保持笔画锐利"""
    S = bs * ss
    bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(bg)
    rad = max(1, int(round(S * r)))
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=rad, fill=(196, 22, 24, 255))
    if border:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=rad, outline=GOLD + (255,), width=max(1, int(round(S * 0.08))))
    bg = bg.resize((bs, bs), Image.LANCZOS)
    f = ImageFont.truetype(FONT_BOLD, fs)
    tmp = Image.new("RGBA", (bs * 3, bs * 3), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((bs, bs), "简", font=f, fill=CREAM + (255,))
    g = tmp.crop(tmp.getbbox())
    bg.alpha_composite(g, ((bs - g.width) // 2, (bs - g.height) // 2))
    return bg


# 每个尺寸的角标参数：bs=边长, fs=字号(仅小尺寸), mode='big'|'small'
PARAMS = {
    256: dict(mode="big", bs=50, bx=6, by=200),
    128: dict(mode="big", bs=25, bx=3, by=100),
    64: dict(mode="small", bs=24, fs=19, bx=0, by=40),
    48: dict(mode="small", bs=22, fs=17, bx=0, by=26),
    32: dict(mode="small", bs=17, fs=14, bx=0, by=15),
    24: dict(mode="small", bs=15, fs=12, bx=0, by=9),
    16: dict(mode="small", bs=12, fs=10, bx=0, by=4),
}


def build_all():
    orig = load_orig()
    out = {}
    for S, p in PARAMS.items():
        base = (orig[S] if S in orig else orig[256].resize((S, S), Image.LANCZOS)).convert("RGBA")
        if p["mode"] == "big":
            b = seal_big(p["bs"])
        else:
            b = seal_small(p["bs"], p["fs"])
        base.alpha_composite(b, (p["bx"], p["by"]))
        out[S] = base
    return out


def _dib(im):
    """PIL RGBA -> ICO 内部 DIB（BITMAPINFOHEADER + BGRA 底朝上 + AND 掩码）"""
    w, h = im.size
    px = im.load()
    hdr = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, 0, 0, 0, 0, 0)
    rows = bytearray()
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b, a = px[x, y]
            rows += bytes((b, g, r, a))
    mask_row = ((w + 31) // 32) * 4
    mask = bytearray()
    for y in range(h - 1, -1, -1):
        row = bytearray(mask_row)
        for x in range(w):
            if px[x, y][3] == 0:
                row[x >> 3] |= 0x80 >> (x & 7)
        mask += row
    return hdr + bytes(rows) + bytes(mask)


def save_ico(imgs, path):
    """小尺寸(<=128)写 DIB、256 写 PNG：兼容性最好"""
    sizes = sorted(imgs)
    blobs = []
    for s in sizes:
        if s >= 256:
            bio = io.BytesIO()
            imgs[s].save(bio, format="PNG")
            blobs.append(bio.getvalue())
        else:
            blobs.append(_dib(imgs[s]))
    out = [struct.pack("<HHH", 0, 1, len(sizes))]
    off = 6 + 16 * len(sizes)
    for s, b in zip(sizes, blobs):
        out.append(struct.pack("<BBBBHHII", s if s < 256 else 0, s if s < 256 else 0, 0, 0, 1, 32, len(b), off))
        off += len(b)
    for b in blobs:
        out.append(b)
    open(path, "wb").write(b"".join(out))


def main():
    imgs = build_all()
    save_ico(imgs, OUT_ICO)
    chk = Image.open(OUT_ICO)
    print("ico saved:", os.path.abspath(OUT_ICO), "sizes:", sorted(s for s, _ in chk.info["sizes"]))
    for S, im in imgs.items():
        im.save(os.path.join(HERE, f"icon_{S}.png"))
    # 预览：一行原生大尺寸 + 一行小尺寸 6x 放大
    sheet = Image.new("RGB", (760, 470), (45, 45, 45))
    x = 10
    for S in (256, 128, 64, 48):
        sheet.paste(imgs[S], (x, 10), imgs[S])
        x += S + 12
    x = 10
    for S in (48, 32, 24, 16):
        z = imgs[S].resize((S * 5, S * 5), Image.NEAREST)
        sheet.paste(z, (x, 290), z)
        x += S * 5 + 14
    sheet.save(os.path.join(HERE, "preview_sizes.png"))
    print("preview saved")


if __name__ == "__main__":
    main()
