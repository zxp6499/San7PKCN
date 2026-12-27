# -*- coding: utf-8 -*-
"""由 mapping.json 生成 s2b_table.h（简体码位 -> Big5 字节对，按码位升序，供二分查找）。

mapping.json 每条记录: [Big5字节对hex, 原繁体字, 简体字, 实际字形used, 乱码字符m, m的码位, GID]
取 used(实际显示的字形字符) -> Big5 字节对，每个字符保留第一条。
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "mapping.json")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "s2b_table.h")

d = json.load(open(MAP, encoding="utf-8"))
tab = {}
for hexp, c, s, used, m, cp_m, gid in d:
    if used not in tab:
        tab[used] = int(hexp, 16)
items = sorted(tab.items(), key=lambda kv: ord(kv[0]))
with open(OUT, "w", encoding="ascii") as f:
    f.write("typedef struct { unsigned int s; unsigned int b; } S2B;\n")
    f.write("static const S2B g_s2b[] = {\n")
    for ch, pair in items:
        f.write("{0x%04X,0x%04X},\n" % (ord(ch), pair))
    f.write("};\n#define S2B_N (sizeof(g_s2b)/sizeof(g_s2b[0]))\n")
print("entries:", len(items), "->", os.path.abspath(OUT))
