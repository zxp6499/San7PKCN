# -*- coding: utf-8 -*-
"""把 San7Kbd.ico 写入 San7Kbd.exe 的资源（RT_ICON + RT_GROUP_ICON），用 UpdateResourceW。"""
import ctypes, os, struct, sys
from ctypes import wintypes

HERE = os.path.dirname(os.path.abspath(__file__))
ICO = os.path.join(HERE, "..", "San7Kbd.ico")
EXE = os.path.join(HERE, "..", "San7Kbd.exe")

k32 = ctypes.windll.kernel32
k32.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
k32.BeginUpdateResourceW.restype = wintypes.HANDLE
k32.UpdateResourceW.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, wintypes.WORD,
                                ctypes.c_void_p, wintypes.DWORD]
k32.UpdateResourceW.restype = wintypes.BOOL
k32.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]
k32.EndUpdateResourceW.restype = wintypes.BOOL


def load_ico(path):
    d = open(path, "rb").read()
    _, _, n = struct.unpack_from("<HHH", d, 0)
    items = []
    for i in range(n):
        w, h, cc, rsv, pl, bc, size, off = struct.unpack_from("<BBBBHHII", d, 6 + 16 * i)
        items.append(dict(w=w or 256, h=h or 256, planes=pl or 1, bc=bc or 32,
                          blob=d[off:off + size]))
    return items


def main():
    items = load_ico(ICO)
    print("ico entries:", [(it["w"], len(it["blob"])) for it in items])
    h = k32.BeginUpdateResourceW(EXE, False)
    if not h:
        print("BeginUpdateResourceW failed:", ctypes.GetLastError()); return 1
    # RT_ICON = 3, 每个尺寸一个资源，id = 1..n
    for i, it in enumerate(items):
        buf = ctypes.create_string_buffer(it["blob"], len(it["blob"]))
        ok = k32.UpdateResourceW(h, 3, i + 1, 0x0409, buf, len(it["blob"]))
        if not ok:
            print("UpdateResource RT_ICON failed:", i, ctypes.GetLastError()); k32.EndUpdateResourceW(h, True); return 2
    # RT_GROUP_ICON = 14, id = 1
    grp = bytearray(struct.pack("<HHH", 0, 1, len(items)))
    for i, it in enumerate(items):
        grp += struct.pack("<BBBBHHIH", it["w"] if it["w"] < 256 else 0, it["h"] if it["h"] < 256 else 0,
                           0, 0, it["planes"], it["bc"], len(it["blob"]), i + 1)
    gbuf = ctypes.create_string_buffer(bytes(grp), len(grp))
    ok = k32.UpdateResourceW(h, 14, 1, 0x0409, gbuf, len(grp))
    if not ok:
        print("UpdateResource RT_GROUP_ICON failed:", ctypes.GetLastError()); k32.EndUpdateResourceW(h, True); return 3
    if not k32.EndUpdateResourceW(h, False):
        print("EndUpdateResourceW failed:", ctypes.GetLastError()); return 4
    print("icon applied ->", os.path.abspath(EXE), os.path.getsize(EXE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
