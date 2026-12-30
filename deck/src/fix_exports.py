# -*- coding: utf-8 -*-
"""把 TCC 导出的 stdcall 修饰名（_timeGetTime@0）原地改回 winmm 的原始导出名（timeGetTime）。

TCC 的 .def 别名不生效，而 PE 导出名是在名字表里用 RVA 指向字符串的；
新名字比旧名字短，直接在同一地址覆写并补 0 即可（导出表不重建）。

用法： python fix_exports.py winmm.dll
"""
import struct
import sys


def fix(path):
    d = bytearray(open(path, "rb").read())
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    nsec = struct.unpack_from("<H", d, pe + 6)[0]
    optsz = struct.unpack_from("<H", d, pe + 20)[0]
    opt = pe + 24
    magic = struct.unpack_from("<H", d, opt)[0]
    assert magic == 0x10B, "not PE32"
    dd = opt + 96
    exp_rva, exp_size = struct.unpack_from("<II", d, dd)
    assert exp_rva, "no export directory"
    secs = []
    for i in range(nsec):
        o = pe + 24 + optsz + i * 40
        vs, va, rs, ro = struct.unpack_from("<IIII", d, o + 8)
        secs.append((va, max(vs, rs), ro))

    def r2o(rva):
        for va, sz, ro in secs:
            if va <= rva < va + sz:
                return ro + (rva - va)
        raise ValueError("bad rva %x" % rva)

    eo = r2o(exp_rva)
    n_names = struct.unpack_from("<I", d, eo + 24)[0]
    aon = r2o(struct.unpack_from("<I", d, eo + 32)[0])
    changed = []
    for i in range(n_names):
        nrva = struct.unpack_from("<I", d, aon + i * 4)[0]
        no = r2o(nrva)
        end = d.index(0, no)
        old = bytes(d[no:end]).decode("ascii")
        new = old
        if old.startswith("_") and "@" in old:
            base, _, suffix = old[1:].rpartition("@")
            if suffix.isdigit() and base:
                new = base
        if new != old:
            nb = new.encode("ascii")
            assert len(nb) <= len(old), "new name longer than old: %s" % old
            d[no:no + len(old)] = nb + b"\0" * (len(old) - len(nb))
            changed.append((old, new))
    open(path, "wb").write(bytes(d))
    return changed


if __name__ == "__main__":
    for p in sys.argv[1:]:
        ch = fix(p)
        print("%s: renamed %d exports" % (p, len(ch)))
        for a, b in ch:
            print("   %-32s -> %s" % (a, b))
