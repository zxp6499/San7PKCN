# -*- coding: utf-8 -*-
"""
构建 San7CN.ttf：
- 字形来源：系统 SimSun
- 字体族名：= CP936(Big5("細明體")) 的 Unicode 串（"灿"+U+E80B+"砰"）
- cmap 重映射：对每个 Big5 双字节对 b，
    游戏在 ACP=936 下把 b 交给 GDI -> 解码成 m = CP936(b)
    我们在字体里令 m 的字形 = 简体化(CP950(b)) 的字形
"""
import argparse, ctypes, json, os, sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
import opencc

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--src", default=r"C:\Windows\Fonts\simsun.ttc")
ap.add_argument("--out", default=os.path.join(HERE, "San7CN.ttf"))
ap.add_argument("--map", default=os.path.join(HERE, "mapping.json"))
ap.add_argument("--tag", default="remap")
args = ap.parse_args()
SRC = args.src
OUT = args.out
MAPJSON = args.map

k32 = ctypes.windll.kernel32

def dec_all(bs, cp):
    buf = ctypes.create_unicode_buffer(len(bs) * 2 + 8)
    n = k32.MultiByteToWideChar(cp, 0, bs, len(bs), buf, len(buf))
    return buf.value[:n] if n > 0 else None

def dec(bs, cp):
    s = dec_all(bs, cp)
    return s if s is not None and len(s) == 1 else None

cc = opencc.OpenCC("t2s")

font = TTFont(SRC, fontNumber=0)
cm = font.getBestCmap()
print("source", SRC, "cmap entries", len(cm))

# ---- 1. 构建映射 ----
moji_to_gid = {}
detail = []
for lead in range(0xA1, 0xFA):
    for trail in list(range(0x40, 0x7F)) + list(range(0xA1, 0xFF)):
        b = bytes([lead, trail])
        c = dec(b, 950)
        if c is None or 0xE000 <= ord(c) <= 0xF8FF:
            continue
        m = dec(b, 936)
        if m is None:
            continue
        s = cc.convert(c) or c
        gid = cm.get(ord(s))
        used = s
        if gid is None:
            # 简体扩展区无字形：退回原繁体字形
            gid = cm.get(ord(c))
            used = c
        if gid is None:
            continue
        cp_m = ord(m)
        # 冲突检查
        if cp_m in moji_to_gid and moji_to_gid[cp_m] != gid:
            print("CONFLICT", hex(cp_m), repr(m), c, s)
            continue
        moji_to_gid[cp_m] = gid
        detail.append([b.hex(), c, s, used, m, hex(cp_m), gid])
print("mappings", len(moji_to_gid))
json.dump(detail, open(MAPJSON, "w", encoding="utf-8"), ensure_ascii=False)

# ---- 2. 重写 cmap：ASCII + 映射 ----
entries = {}
# 基础 ASCII / Latin1 保持原样
for cp in list(range(0x20, 0x7F)) + list(range(0xA0, 0x100)):
    g = cm.get(cp)
    if g:
        entries[cp] = g
# 重映射
entries.update(moji_to_gid)

sub = CmapSubtable.newSubtable(4)
sub.platformID = 3
sub.platEncID = 1
sub.language = 0
sub.cmap = entries
# 移除所有旧表，只保留一个 format 4 (3,1)
font["cmap"].tables = [sub]
print("cmap entries", len(entries))

# ---- 3. 名称表 ----
FAMILY = dec_all("細明體".encode("big5"), 936)   # 灿 + U+E80B + 砰
assert FAMILY and len(FAMILY) == 3, repr(FAMILY)
print("family name:", [hex(ord(ch)) for ch in FAMILY])

name = font["name"]
name.names = []
def add_name(nid, s, pid=3, eid=1, lang=0x409):
    name.setName(s, nid, pid, eid, lang)

for lang in (0x409, 0x404, 0x804):
    add_name(1, FAMILY, 3, 1, lang)      # family
    add_name(2, "Regular", 3, 1, lang)   # subfamily
    add_name(3, "San7CN;%s" % args.tag, 3, 1, lang)
    add_name(4, FAMILY, 3, 1, lang)      # full name
add_name(6, "San7CN", 3, 1, 0x409)       # postscript
add_name(16, FAMILY, 3, 1, 0x409)
# 其它必须的 nameID
add_name(0, "(c) KOEI TECMO / remap for zh-CN display", 3, 1, 0x409)
add_name(5, "Version 1.00", 3, 1, 0x409)
add_name(13, "Remap font: CP936 mojibake -> Simplified glyph", 3, 1, 0x409)

# ---- 4. OS/2 字符集授权位：同时声明 936 与 950 ----
os2 = font["OS/2"]
os2.ulCodePageRange1 = (os2.ulCodePageRange1 | 0x40000 | 0x80000)
print("codepage range1", hex(os2.ulCodePageRange1))
# 语言/字符集字段
font["head"].fontRevision = 1.0
# 去掉数字签名（改动后已失效，且 GDI 不需要）
if "DSIG" in font:
    del font["DSIG"]
font.save(OUT)
print("saved", OUT, os.path.getsize(OUT))
