# -*- coding: utf-8 -*-
"""
三國志VII with 威力加強版（Steam 繁体版）简体显示字体 —— 卸载脚本
删除用户字体文件与注册表项，并通知系统卸载字体。
"""
import ctypes
import os
import sys
import winreg

VALUE_NAME = "San7CN (TrueType)"
REG_PATH = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"


def main():
    dst = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "Windows", "Fonts", "San7CN.ttf")
    try:
        ctypes.windll.gdi32.RemoveFontResourceW(dst)
    except Exception:
        pass
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k, VALUE_NAME)
    except FileNotFoundError:
        pass
    if os.path.exists(dst):
        os.remove(dst)
    ctypes.windll.user32.PostMessageW(0xFFFF, 0x001D, 0, 0)
    print("已卸载。游戏恢复为原来的状态（需重新启动游戏）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
