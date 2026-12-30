#!/usr/bin/env bash
# install_deck.sh —— Steam Deck (SteamOS) 版《三國志VII 威力加強版》简体补丁安装脚本
#
# 用法（在 San7Deck 目录里）：
#   bash install_deck.sh            # 自动找游戏目录并安装 winmm.dll + San7CN.ttf
#   bash install_deck.sh /path/to/San7WPK   # 手动指定游戏目录
#   bash install_deck.sh --uninstall        # 卸载（删除游戏目录里的 winmm.dll 和 San7CN.ttf）
#
# 说明：不修改游戏原有任何文件，只在游戏目录新增两个文件：
#   winmm.dll    —— 转发全部 winmm 导出 + 进程私有加载字体 + 输入修复钩子
#   San7CN.ttf   —— 重映射简体字体（重命名后的「細明體」显示为简体）
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
UNINSTALL=0
GAME=""
for a in "$@"; do
  case "$a" in
    --uninstall|-u) UNINSTALL=1 ;;
    *) GAME="$a" ;;
  esac
done

find_game() {
  local c vdf p
  for c in \
    "$HOME/.steam/steam/steamapps/common/San7WPK" \
    "$HOME/.local/share/Steam/steamapps/common/San7WPK" \
    "$HOME/.steam/root/steamapps/common/San7WPK" \
    "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/San7WPK" \
    "/run/media/mmcblk0p1/steamapps/common/San7WPK"; do
    if [ -f "$c/San7WPK.exe" ]; then echo "$c"; return 0; fi
  done
  for vdf in \
    "$HOME/.steam/steam/steamapps/libraryfolders.vdf" \
    "$HOME/.local/share/Steam/steamapps/libraryfolders.vdf" \
    "$HOME/.steam/root/steamapps/libraryfolders.vdf"; do
    [ -f "$vdf" ] || continue
    while IFS= read -r p; do
      p="$(printf '%s' "$p" | sed 's/\\\\/\//g')"
      if [ -f "$p/steamapps/common/San7WPK/San7WPK.exe" ]; then
        echo "$p/steamapps/common/San7WPK"; return 0
      fi
    done < <(grep -oE '"path"[[:space:]]+"[^"]+"' "$vdf" 2>/dev/null | sed -E 's/.*"path"[[:space:]]+"([^"]+)".*/\1/')
  done
  return 1
}

if [ -z "$GAME" ]; then
  GAME="$(find_game)" || {
    echo "未找到游戏目录（steamapps/common/San7WPK）。"
    echo "请手动指定： bash install_deck.sh /路径/到/San7WPK"
    exit 1
  }
fi
if [ ! -f "$GAME/San7WPK.exe" ]; then
  echo "错误： $GAME 里没有 San7WPK.exe，请确认指向的是游戏目录。"
  exit 1
fi

if [ "$UNINSTALL" = "1" ]; then
  rm -f "$GAME/winmm.dll" "$GAME/San7CN.ttf"
  echo "已从 $GAME 移除 winmm.dll 和 San7CN.ttf。"
  echo "别忘了到 Steam 里清掉该游戏的启动选项。"
  exit 0
fi

for f in winmm.dll San7CN.ttf; do
  if [ ! -f "$HERE/$f" ]; then
    echo "错误：缺少文件 $HERE/$f（请把 San7Deck.zip 完整解压后在本目录运行）"
    exit 1
  fi
done

cp -f "$HERE/winmm.dll" "$GAME/winmm.dll"
cp -f "$HERE/San7CN.ttf" "$GAME/San7CN.ttf"
echo "已安装到： $GAME"
echo "  winmm.dll ($(wc -c < "$GAME/winmm.dll" | tr -d ' ') 字节)"
echo "  San7CN.ttf ($(wc -c < "$GAME/San7CN.ttf" | tr -d ' ') 字节)"
echo
echo "最后一步（只需做一次）：Steam 库里右键「三國志VII 威力加強版」→ 属性 → 通用 → 启动选项，粘贴："
echo
echo '  WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%'
echo
echo "然后正常开始游戏：启动器里点「開始遊戲」，显示模式选「全螢幕顯示」或「視窗顯示」。"
echo "卸载： bash install_deck.sh --uninstall"
