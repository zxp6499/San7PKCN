# San7Deck —— Steam Deck 版《三國志VII 威力加強版》简体补丁

在 Steam Deck（SteamOS / Proton）上把中文显示成简体、并修复「登录武将」等处中文输入乱码的补丁。
**不修改游戏原有文件**，不装系统字体，不需要启动器程序。

## 文件

| 文件 | 作用 |
|---|---|
| `winmm.dll` | 32 位代理 DLL：把游戏对 winmm 的全部调用转给系统 winmm（声音/CD 照旧）；同时把 `San7CN.ttf` 进程私有加载进游戏，并挂窗口钩子修正输入法输入（GBK→Big5） |
| `San7CN.ttf` | 重映射简体字体（游戏请求的「細明體」在简体代码页下的乱码族名 → 简体字形） |
| `install_deck.sh` | 一键把上面两个文件复制到游戏目录（自动找 Steam 库） |

## 安装（桌面模式）

1. 把 `San7Deck` 整个文件夹（解压 `San7Deck.zip` 得到）放到 Deck 上，例如 `/home/deck/Downloads/San7Deck`。
2. 桌面模式打开 Konsole，执行：
   ```bash
   cd ~/Downloads/San7Deck
   bash install_deck.sh
   ```
   脚本会自动找到 `steamapps/common/San7WPK` 并复制 `winmm.dll`、`San7CN.ttf`（找不到时可手动指定路径：`bash install_deck.sh /路径/San7WPK`）。
3. 回到 Steam（游戏模式即可）：库 → 右键「三國志VII 威力加強版」→ **属性 → 通用 → 启动选项**，粘贴：
   ```
   WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%
   ```

## 运行

正常开始游戏即可。**这个游戏会先出启动器**：

1. 启动器窗口（按钮是繁体位图，属正常）→ 点 **開始遊戲**（触屏或右触控板移动鼠标点）。
2. 首次或按需出现显示模式选择：**全螢幕顯示 / 視窗顯示**（三选一，别点「啟動中止」）。
3. 进入游戏后，剧本说明、武将列表、列传等**动态文本都是简体**；按钮、标题等预渲染位图仍是繁体。

> 手柄操作时：Steam 键 → 控制器设置里把右触控板设为「鼠标」即可点启动器和游戏菜单；
> 也可以在桌面模式下用鼠标键盘先看一眼。

## 为什么启动选项要这么写

- `WINEDLLOVERRIDES="winmm=n,b"`：让 Proton/Wine 优先加载游戏目录里的原生 `winmm.dll`（我们的代理），没有它 Wine 会用自带的 winmm，补丁不生效。
- `LC_ALL=zh_CN.UTF-8`：让 Proton 里游戏的 ANSI 代码页是 936（简体），这是字体映射方案的前提；与系统语言无关，不影响 Steam 界面。

## 已知边界

- **中文输入**：游戏内输入框的中文输入依赖输入法把字符以 `WM_IME_CHAR`（GBK 双字节）或 Unicode `WM_CHAR` 送进游戏，代理两种都会转换。Deck 上用 Steam 虚拟键盘/系统输入法的实际表现未在真机验证（Windows 上已验证：拼音输入「张」「刘备」正常显示为简体）。英文、数字输入不受影响。
- 16 位色/全屏模式下的观感与 Windows 原版一致，无额外改动。
- 若游戏更新覆盖了 `steamapps/common/San7WPK`，重新执行一次 `install_deck.sh` 即可（新增文件一般不会被 Steam 校验删除）。
- 仅适用于 Steam AppID 628030 的 32 位 `San7WPK.exe`（繁体中文 2017 复刻版）。

## 卸载

```bash
cd ~/Downloads/San7Deck
bash install_deck.sh --uninstall     # 删除游戏目录里的 winmm.dll 和 San7CN.ttf
```
再到 Steam 启动选项里清掉那行命令即可恢复原样。

## 说明

- 不含任何游戏文件；`San7CN.ttf` 由系统宋体字形重映射生成，仅用于本游戏的显示兼容。
- 游戏版权归 KOEI TECMO 所有。
- 源码在仓库 `deck/` 目录：`src/winmm_proxy.c`（代理 + 钩子 + 字体加载）、`src/winmm_exports.inc`（199 个导出转发桩，由 `tools/gen_winmm_exports.py` 生成）、`src/s2b_table.h`（简体→Big5 映射表）。
- 构建（Windows 上 32 位 TCC）：`sh build.sh`（需要 `tcc` 与 Python 3；`src/fix_exports.py` 把 TCC 的 `_name@N` 导出名改回 `name`）。
