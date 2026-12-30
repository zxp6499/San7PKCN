#!/bin/sh
# build.sh —— 在 Linux/Windows 上用 32 位 TinyCC 重新编译 winmm.dll（Steam Deck 版代理）
#
# 依赖：
#   1. 32 位 TCC (tcc-0.9.27-win32-bin)：解压到任意目录，tcc.exe 可在 PATH，
#      或设置环境变量 TCC=/path/to/tcc
#   2. Python 3（用来把导出名 _name@N 原地改回 name）
#
# 用法（在 deck/ 目录下）：
#   sh build.sh            # 生成 winmm.dll
set -e
cd "$(dirname "$0")"
TCC="${TCC:-tcc}"
PY="${PYTHON:-python}"

# 若修改了 src/winmm_protos.json 或 src/winmm_exports.txt，先重新生成转发桩
"$PY" tools/gen_winmm_exports.py

"$TCC" -shared -o winmm.dll src/winmm_proxy.c
"$PY" src/fix_exports.py winmm.dll
rm -f winmm.def

"$PY" - <<'EOF'
import sys
try:
    import pefile
except Exception:
    print("pefile not installed; skip export verification")
    sys.exit(0)
pe = pefile.PE("winmm.dll")
names = sorted(e.name.decode() for e in pe.DIRECTORY_ENTRY_EXPORT.symbols)
want = set(l.strip() for l in open("src/winmm_exports.txt") if l.strip())
assert len(names) == len(want) and set(names) == want, (set(want) - set(names), set(names) - set(want))
assert not any("@" in n or n.startswith("_") for n in names), "decorated export name left"
print("winmm.dll OK: %d exports, machine=%#x, %d bytes" % (len(names), pe.FILE_HEADER.Machine, len(open("winmm.dll","rb").read())))
EOF
