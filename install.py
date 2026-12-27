# -*- coding: utf-8 -*-
"""
三國志VII with 威力加強版（Steam 繁体版）简体显示字体 —— 安装脚本
把 San7CN.ttf 装到当前用户的字体目录并登记注册表，立即生效（无需重启）。
"""
import ctypes
import os
import shutil
import sys
import winreg

HERE = os.path.dirname(os.path.abspath(__file__))
def _find_src():
    for p in (os.path.join(HERE, "San7CN.ttf"), os.path.join(HERE, "San7Kbd", "San7CN.ttf"),
              os.path.join(HERE, "inputfix", "San7CN.ttf")):
        if os.path.exists(p):
            return p
    return None
SRC = _find_src()
VALUE_NAME = "San7CN (TrueType)"
REG_PATH = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"


def target_dir():
    return os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "Windows", "Fonts")


def main():
    if not SRC:
        print("找不到 San7CN.ttf：请把 Release 里的 San7CN.ttf 放到本目录或 San7Kbd/ 子目录，或先运行 01_build_font.py 生成")
        return 1
    d = target_dir()
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, "San7CN.ttf")
    if os.path.exists(dst):
        try:
            ctypes.windll.gdi32.RemoveFontResourceW(dst)
        except Exception:
            pass
    shutil.copyfile(SRC, dst)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_PATH) as k:
        winreg.SetValueEx(k, VALUE_NAME, 0, winreg.REG_SZ, dst)
    n = ctypes.windll.gdi32.AddFontResourceW(dst)
    ctypes.windll.user32.PostMessageW(0xFFFF, 0x001D, 0, 0)  # WM_FONTCHANGE
    print("已安装字体：%s（GDI 返回 %d）" % (dst, n))
    print("现在启动游戏即可看到简体中文（原游戏文件未改动）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
