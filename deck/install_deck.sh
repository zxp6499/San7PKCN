#!/usr/bin/env bash
# install_deck.sh —— Steam Deck (SteamOS) / Linux 下部署《三國志VII / VIII 威力加強版》简体补丁
#
# 用法（在 SanPKCN 目录里）：
#   bash install_deck.sh                    # 自动找全部游戏目录（San7WPK / San8WPK）并安装
#   bash install_deck.sh /path/to/San7WPK   # 手动指定游戏目录（San7WPK 或 San8WPK 均可）
#   bash install_deck.sh --uninstall        # 卸载（删除游戏目录里的 winmm.dll 和 SanPKCN.ttf）
#
# 安装内容（不改游戏原有文件，只在游戏目录新增两个文件）：
#   winmm.dll    —— 转发全部 winmm 导出 + 进程私有加载字体 + 输入修复钩子（三国志7/8 通用）
#   SanPKCN.ttf  —— 重映射简体字体（游戏请求的「細明體」在简体代码页下显示为简体）
#
# 装完后还要在 Steam 里给对应游戏加启动选项：
#   WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%
set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
UNINSTALL=0
MANUAL=""
for a in "$@"; do
  case "$a" in
    --uninstall|-u) UNINSTALL=1 ;;
    *) MANUAL="$a" ;;
  esac
done

GAME_DIRS=()
add_dir() {
  local d="$1" e
  [ -d "$d" ] || return 0
  if [ -f "$d/San7WPK.exe" ] || [ -f "$d/San8WPK.exe" ]; then
    for e in ${GAME_DIRS[@]+"${GAME_DIRS[@]}"}; do [ "$e" = "$d" ] && return 0; done
    GAME_DIRS+=("$d")
  fi
}

find_games() {
  local b p vdf
  for b in \
    "$HOME/.steam/steam/steamapps" \
    "$HOME/.local/share/Steam/steamapps" \
    "$HOME/.steam/root/steamapps" \
    "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps" \
    "/run/media/mmcblk0p1/steamapps"; do
    add_dir "$b/common/San7WPK"
    add_dir "$b/common/San8WPK"
  done
  for vdf in \
    "$HOME/.steam/steam/steamapps/libraryfolders.vdf" \
    "$HOME/.local/share/Steam/steamapps/libraryfolders.vdf" \
    "$HOME/.steam/root/steamapps/libraryfolders.vdf" \
    "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/libraryfolders.vdf"; do
    [ -f "$vdf" ] || continue
    while IFS= read -r p; do
      p="$(printf '%s' "$p" | sed 's/\\\\/\//g')"
      add_dir "$p/steamapps/common/San7WPK"
      add_dir "$p/steamapps/common/San8WPK"
    done < <(grep -oE '"path"[[:space:]]+"[^"]+"' "$vdf" 2>/dev/null | sed -E 's/.*"path"[[:space:]]+"([^"]+)".*/\1/')
  done
}

if [ -n "$MANUAL" ]; then
  if [ ! -f "$MANUAL/San7WPK.exe" ] && [ ! -f "$MANUAL/San8WPK.exe" ]; then
    echo "错误： $MANUAL 里没有 San7WPK.exe 或 San8WPK.exe，请指向游戏目录。"
    exit 1
  fi
  GAME_DIRS+=("$MANUAL")
else
  find_games
fi

if [ "${#GAME_DIRS[@]}" = "0" ]; then
  echo "未找到游戏目录（steamapps/common/San7WPK 或 San8WPK）。"
  echo "请手动指定： bash install_deck.sh /路径/到/San7WPK   （或 San8WPK）"
  exit 1
fi

if [ "$UNINSTALL" = "1" ]; then
  for g in "${GAME_DIRS[@]}"; do
    rm -f "$g/winmm.dll" "$g/SanPKCN.ttf"
    echo "已从 $g 移除 winmm.dll 和 SanPKCN.ttf。"
  done
  echo "别忘了到 Steam 里清掉对应游戏的启动选项。"
  exit 0
fi

for f in winmm.dll SanPKCN.ttf; do
  if [ ! -f "$HERE/$f" ]; then
    echo "错误：缺少文件 $HERE/$f（请把 SanPKCN.zip 完整解压后在本目录运行）"
    exit 1
  fi
done

for g in "${GAME_DIRS[@]}"; do
  cp -f "$HERE/winmm.dll" "$g/winmm.dll"
  cp -f "$HERE/SanPKCN.ttf" "$g/SanPKCN.ttf"
  echo "已安装到： $g"
done
echo "  winmm.dll ($(wc -c < "$HERE/winmm.dll" | tr -d ' ') 字节)"
echo "  SanPKCN.ttf ($(wc -c < "$HERE/SanPKCN.ttf" | tr -d ' ') 字节)"
echo
echo "最后一步（每个装了的游戏各做一次）：Steam 库右键游戏 → 属性 → 通用 → 启动选项，粘贴："
echo
echo '  WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%'
echo
echo "然后正常开始游戏：启动器里点「開始遊戲」，显示模式选「全螢幕顯示」或「視窗顯示」。"
echo "卸载： bash install_deck.sh --uninstall"
