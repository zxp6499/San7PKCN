# SanPKCN —— 《三國志VII / VIII 威力加強版》简体补丁（winmm 通用版）

把 **Steam 版《三國志VII with 威力加強版》** 和 **《三國志VIII with 威力加強版》**（繁体中文）的界面变成简体中文，
并修复「登录武将」等处输入中文乱码的问题。**Windows 10/11 与 Steam Deck (SteamOS / Proton) 通用**，
两款游戏用同一套文件。

**不修改游戏原有文件**，不装系统字体，不需要启动器程序。

## 文件

| 文件 | 作用 |
|---|---|
| `winmm.dll` | 32 位代理 DLL：把游戏对 winmm 的全部 199 个导出转给系统 winmm（声音 / CD 照旧）；同时把 `SanPKCN.ttf` 进程私有加载进游戏，并挂窗口钩子修正输入（GBK→Big5） |
| `SanPKCN.ttf` | 重映射简体字体（游戏请求的「細明體」在简体代码页下的乱码族名 → 简体字形） |
| `install_deck.sh` | Steam Deck / Linux 一键安装脚本：把上面两个文件复制进游戏目录（自动找 San7WPK / San8WPK） |
| `README.md` | 本说明 |

## Windows 10 / 11 安装（最简单）

1. 退出游戏。
2. 把 `winmm.dll` 和 `SanPKCN.ttf` 复制进游戏目录（把哪个游戏变成简体就放哪个目录；两个都放也行）：
   - 三国志VII：`Steam\steamapps\common\San7WPK\`
   - 三国志VIII：`Steam\steamapps\common\San8WPK\`
   （Steam 库 → 右键游戏 → 管理 → 浏览本地文件）
3. 直接从 Steam 正常启动游戏即可，**不需要启动选项、不需要额外程序**（Windows 加载 DLL 时应用目录优先）。

卸载：删除游戏目录里的 `winmm.dll` 和 `SanPKCN.ttf`。

## Steam Deck / Linux 安装（桌面模式）

1. 把 `SanPKCN` 文件夹（解压 `SanPKCN.zip` 得到）放到 Deck 上，例如 `/home/deck/Downloads/SanPKCN`。
2. 桌面模式打开 Konsole：
   ```bash
   cd ~/Downloads/SanPKCN
   bash install_deck.sh
   ```
   脚本会自动找 `steamapps/common/San7WPK` 与 `San8WPK` 并复制两个文件（只有一个游戏就只装那个；
   也可手动指定：`bash install_deck.sh /路径/San7WPK`）。
3. 回到 Steam：库 → 右键游戏 → **属性 → 通用 → 启动选项**，粘贴：
   ```
   WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%
   ```
   （装了两个游戏就两个都加。）

### 为什么 Deck 要加启动选项

- `WINEDLLOVERRIDES="winmm=n,b"`：让 Proton/Wine 优先加载游戏目录里的原生 `winmm.dll`（代理）；不加的话 Wine 会用自带 winmm，补丁不生效。
- `LC_ALL=zh_CN.UTF-8`：让 Proton 里游戏的 ANSI 代码页是 936（简体），这是字体映射方案的前提；与系统语言无关，不影响 Steam 界面。
- Windows 上不需要这两项（应用目录优先、系统本来就是 936）。

## 运行

正常开始游戏即可。**这两款游戏会先出启动器**：

1. 启动器窗口（按钮是繁体位图，属正常）→ 点 **開始遊戲**（触屏或右触控板移动鼠标点）。
2. 按需出现显示模式选择：**全螢幕顯示 / 視窗顯示**（别点「啟動中止」）。
3. 进游戏后，剧本说明、武将列表 / 列传、新武将界面说明等**动态文本都是简体**；按钮、标题、章节名等
   预先画好的位图仍是繁体。

> 手柄操作时：Steam 键 → 控制器设置里把右触控板设为「鼠标」即可点启动器和游戏菜单。

## 已知边界

- 中文输入：代理同时处理 `WM_IME_CHAR`（GBK 双字节）与 Unicode `WM_CHAR`。Windows 上已验证拼音输入
  「张」正常显示为简体（三国志7、8 都测过）；Deck 上依赖 Steam 虚拟键盘/输入法的实际表现未真机验证。
  英文、数字输入不受影响。
- 若游戏更新覆盖了目录，重新复制两个文件 / 重新执行 `install_deck.sh` 即可（新增文件一般不会被 Steam 校验删除）。
- 只适用于 Steam 的繁体中文 32 位版：`San7WPK.exe`（AppID 628030）、`San8WPK.exe`（AppID 628040）。
  两款游戏请求的字体名都是「細明體」，所以同一套 `SanPKCN.ttf` 通用。

## 卸载

- Windows：删掉游戏目录里的 `winmm.dll` 和 `SanPKCN.ttf`。
- Deck：`bash install_deck.sh --uninstall`，再到 Steam 里清掉启动选项。

## 说明

- 不含任何游戏文件；`SanPKCN.ttf` 由系统宋体字形重映射生成，仅用于这两款游戏的显示兼容。
- 游戏版权归 KOEI TECMO 所有。
- 源码：`src/winmm_proxy.c`（代理 + 钩子 + 字体加载）、`src/winmm_exports.inc`（199 个导出转发桩，由
  `tools/gen_winmm_exports.py` 生成）、`src/s2b_table.h`（简体→Big5 映射表）、`src/fix_exports.py`
  （把 TCC 的 `_name@N` 导出名改回 `name`）。
- 构建（Windows 上 32 位 TCC）：`sh build.sh`（需要 `tcc` 与 Python 3）。
