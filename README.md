# SanPKCN · 三国志VII / VIII with 威力加强版 简体中文化补丁

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11%20%C2%B7%20Steam%20Deck-lightgrey)
![Game](https://img.shields.io/badge/game-Steam%20628030%20%2F%20628040-orange)

让 **Steam 版《三國志VII with 威力加強版》** 与 **《三國志VIII with 威力加強版》**（繁体中文）的 **界面显示简体中文**，
并 **修复「登录武将」等场景输入中文变成乱码** 的问题。

> **不改游戏文件 · 不装字体 · 不用启动器** —— 把 `winmm.dll` 和 `SanPKCN.ttf` 复制进游戏目录即可，Windows 与 Steam Deck 通用。

---

## 效果预览

| 三国志VII · 剧本说明 → 简体 | 三国志VIII · 剧本说明 → 简体 |
|:---:|:---:|
| ![三国志VII 剧本说明](docs/scenario.jpg) | ![三国志VIII 剧本说明](docs/san8_scenario.jpg) |

| 三国志VIII · 新武将输入 `zhang` → 张 | Steam Deck · 登录武将输入 → 张 |
|:---:|:---:|
| ![三国志VIII 输入](docs/san8_input.png) | ![Deck 输入](docs/deck_input.png) |

> 说明：按钮、标题、章节名等「预先画好的位图文字」仍是原繁体字形（属于图片，字体无法替换）。

---

## 特性

- **两款游戏同一套文件**：三国志VII（`San7WPK.exe`，AppID 628030）与 三国志VIII（`San8WPK.exe`，AppID 628040）都用 `winmm.dll` + `SanPKCN.ttf`，不用分别处理。
- **界面简体化**：剧本说明、武将名 / 列传、都市数据、新武将界面说明等动态文本全部显示简体。
- **输入修复**：在「新武将 / 登录武将」的姓名、字等输入栏里用中文输入法正常打字（拼音选字、词组、退格均正常）。
- **真正免安装**：代理 `winmm.dll` 把字体以「进程私有（`FR_PRIVATE`）」方式加载进游戏，不写注册表、不复制字体到系统、不影响其他程序。
- **不改游戏文件**：只在游戏目录新增 `winmm.dll`、`SanPKCN.ttf` 两个文件，Steam 校验不受影响；卸载删掉即可。
- **Windows / Steam Deck 通用**：同一个 `winmm.dll`、同一份字体、同一份输入转换表。
- **干净**：没有常驻进程、没有启动器程序。

---

## 快速使用

### Windows 10 / 11

1. 退出游戏。下载 [Releases](../../releases/latest) 的 `SanPKCN.zip` 并解压。
2. 把 `winmm.dll` 和 `SanPKCN.ttf` 复制进游戏目录（哪个游戏要简体就放哪个目录，两个都放也行）：

   | 游戏 | AppID | 游戏目录 |
   |---|---|---|
   | 三國志VII with 威力加強版 | 628030 | `steamapps\common\San7WPK\` |
   | 三國志VIII with 威力加強版 | 628040 | `steamapps\common\San8WPK\` |

   （Steam 库 → 右键游戏 → 管理 → 浏览本地文件）
3. 直接从 Steam 启动游戏即可。**不需要启动选项，也不需要额外程序**（Windows 加载 DLL 时应用目录优先）。

卸载：删掉游戏目录里的 `winmm.dll` 和 `SanPKCN.ttf`。

### Steam Deck（SteamOS / Proton）

1. 把 `SanPKCN.zip` 解压到 Deck（例如 `~/Downloads/SanPKCN`）。
2. 桌面模式打开 Konsole：
   ```bash
   cd ~/Downloads/SanPKCN
   bash install_deck.sh
   ```
   脚本会自动找到 `steamapps/common/San7WPK` 与 `San8WPK` 并复制两个文件（也可手动指定：`bash install_deck.sh /路径/San8WPK`）。
3. 回 Steam：库 → 右键游戏 → 属性 → 通用 → 启动选项，粘贴：
   ```
   WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%
   ```
4. 启动游戏 → 启动器里点「開始遊戲」→ 显示模式选「全螢幕顯示」或「視窗顯示」。

卸载：`bash install_deck.sh --uninstall`，再到 Steam 清掉启动选项。详见 [`deck/README.md`](deck/README.md)。

---

## 工作原理

### 1. 为什么会乱码

两款游戏都是 2000 年代风格的 **ANSI（MBCS）** 程序：文本按 **Big5（CP950）** 存储，GDI 用 `TextOutA` / `CreateFontIndirectA` 之类 A 版接口绘制，字体名是 Big5 字节的「細明體」。
在简体系统（ANSI 代码页 936）下，GDI 把这些字节按 GBK 解码 → 显示成乱码；系统里也没有「細明體」这个字体。

### 2. 重映射字体 `SanPKCN.ttf`

- 游戏向系统要的字体族名，在 CP936 下被解码成 `灿 U+E80B 砰`（Big5「細明體」字节的乱码串）。
- 我们生成一个字体：**族名就叫这个乱码串**，字形取系统宋体；并把 cmap 重写为：
  对 Big5 全部 19720 个字节对，`CP936(字节对)` 解码出的乱码码位 → 显示 `繁→简(CP950(字节对))` 的简体字形
  （13562 条映射，447 个无简化对应字的生僻字回退原繁体字形）。
- 结果：游戏字节不变，GDI 先把 Big5 字节解成乱码码位，**字体再把这些码位画成简体字形**，动态文本自然全变简体。

### 3. `winmm.dll` 代理（为什么是 winmm）

`winmm.dll` 是两款游戏都会在启动时加载的**系统 DLL**：
`San7WPK.exe` / `San8WPK.exe` 都静态导入它的 `timeGetTime`、`mciSendCommandA`，`koeisnd.dll` / `koeicda.dll` / `KDvdDSnd.dll` 等导入 `waveOut*`、`mmio*`、`mci*`。

- 把同名的 `winmm.dll` 放进游戏目录：Windows 上应用目录优先，自动加载我们的版本；Steam Deck 上用 `WINEDLLOVERRIDES="winmm=n,b"` 让 Proton/Wine 优先加载原生 DLL。
- 代理做了三件事：
  1. **转发全部 199 个 winmm 导出**到系统 `C:/Windows/system32/winmm.dll`（按每个 API 的参数个数生成 stdcall 转发桩；导出集合 = Windows winmm 导出 ∪ Wine winmm.spec 导出，缺一个都可能导致启动器 / Steam 组件加载失败）；
  2. **进程私有加载字体**：把同目录 `SanPKCN.ttf` 以 `AddFontResourceExA(..., FR_PRIVATE, 0)` 加进游戏进程（由工作线程执行，避开加载锁；此时游戏还没创建任何字体句柄）；
  3. **输入修复**（见下）。

### 4. 输入修复

- 中文输入法提交字符时给游戏的是 `WM_IME_CHAR`（GBK 双字节，如 张 = `0xD5C5`），游戏按 Big5 存 → 存成别的字。
- 代理的工作线程对游戏进程的窗口子类化（`SetWindowLong(GWL_WNDPROC)`），并在主窗口出现后对游戏 GUI 线程补一个 `WH_CALLWNDPROC` 钩子；两条路径都走同一张临界区保护的表。
- 窗口过程里把 `WM_IME_CHAR` 的 GBK 双字节转成对应 **Big5 字节对**（张 → 張 `0xB169`，查 `s2b_table.h`，由 `mapping.json` 反向生成，13181 条）；`WM_CHAR` 带 Unicode 字符时也做转换。
- 游戏按 Big5 存下来，重映射字体再显示成简体「张」。
- 代理**不依赖窗口类名**：按「本进程的顶层窗口」找主窗口，所以三国志7（`KOEI_SAN7PKWINDOW`）与三国志8（`KOEI_SAN8PKWINDOW`）通用。

### 5. 为什么三国志8也能直接用

三国志8的 `San8WPK.exe` 同样是 32 位 ANSI 程序、同样请求「細明體」、同样从 winmm 导入 `timeGetTime` / `mciSendCommandA`；
测试中同一份 `winmm.dll` + `SanPKCN.ttf` 在三国志8上简体显示与拼音输入都正常，因此不另做文件。

---

## 仓库结构

```
SanPKCN/
├─ 01_build_font.py          重映射字体生成脚本（产出 SanPKCN.ttf + mapping.json）
├─ mapping.json              字体映射明细（13562 条）
├─ s2b_table.h               简→Big5 查表（13181 条，由 tools/gen_s2b.py 生成）
├─ tools/
│  └─ gen_s2b.py             mapping.json → s2b_table.h
├─ deck/                     winmm 代理源码与安装脚本（Windows / Steam Deck 通用）
│  ├─ src/winmm_proxy.c            代理 winmm.dll：转发 199 个导出 + 私有字体 + 输入钩子
│  ├─ src/winmm_exports.inc        导出转发桩（由 tools/gen_winmm_exports.py 生成）
│  ├─ src/winmm_exports.txt        需要导出的 199 个名字
│  ├─ src/winmm_protos.json        各导出参数个数（来自 Wine winmm.spec 签名）
│  ├─ src/s2b_table.h              与根目录同一份
│  ├─ src/fix_exports.py           把 TCC 的 `_name@N` 导出名改回 `name`
│  ├─ tools/gen_winmm_exports.py   winmm_protos.json + winmm_exports.txt → winmm_exports.inc
│  ├─ install_deck.sh              Deck/Linux 一键安装 / 卸载
│  ├─ build.sh                     用 32 位 TCC 重编 winmm.dll
│  └─ README.md                    Deck 使用说明
├─ docs/                     README 配图
└─ LICENSE                   Apache-2.0
```

编译产物 `winmm.dll` 与字体 `SanPKCN.ttf` **不随仓库提交**，见 [Releases](../../releases/latest)。

---

## 从源码构建

### 1) `winmm.dll`

需要 32 位 TinyCC（`tcc-0.9.27-win32-bin`，`tcc.exe` 在 PATH 或设 `TCC=`）与 Python 3：

```bash
cd deck
sh build.sh          # 生成转发桩 → 编译 → 修导出名 → 校验 199 个导出
```

要点（都是踩过的坑）：

- 转发桩必须知道参数个数：通用无参桩用 `call` 调用真实函数时，桩自身的栈帧夹在参数与返回地址之间，真实函数读到垃圾参数（`mmioStringToFOURCCA` 返回 `0x8b55ff8b` → 游戏报「初期化聲音失敗」）。
- TCC 会把 `f ? ((F)f)() : 0`（无参桩）误编译成 `call <变量地址>` 跳进数据区崩溃，必须写 `if (!f) return 0; return ((F)f)();`。
- TCC 的 stdcall 导出名带修饰（`_timeGetTime@0`），`src/fix_exports.py` 在 PE 导出名表里原地改成 `timeGetTime`。
- 导出必须完整 199 个：只导游戏直接用到的那几个时，Steam 注入的覆盖层 / steamclient 会因缺导出加载失败，启动器被 Steam 反复重启。

### 2) `SanPKCN.ttf`

在装有宋体、fonttools、opencc 的 Windows 上（Python 3）：

```bash
python 01_build_font.py --src C:/Windows/Fonts/simsun.ttc --out SanPKCN.ttf --tag SimSun-remap
```

---

## 常见问题

**为什么不再用启动器（San7Kbd.exe）？**
winmm 代理随游戏进程启动即加载，比「启动器再注入」更早、更稳；而且 SteamOS 的 Wine 不支持跨进程全局钩子，启动器方案在 Steam Deck 上用不了。winmm 方案在 Windows 10/11 和 Steam Deck 都验证通过。

**会不会影响声音 / CD 音轨？**
不会。199 个 winmm 导出（`waveOut*`、`mmio*`、`mci*`、`timeGetTime` 等）全部按原参数转发到系统自带的 winmm.dll。

**Steam 会校验失败吗？**
不会。没有修改任何游戏原文件，只新增了两个文件。

**杀毒软件报毒？**
`winmm.dll` 是无签名自编译 DLL，可能被启发式误报；介意可自行用 `deck/` 源码编译。

**为什么 Windows 不用设启动选项，Deck 要？**
Windows 加载 DLL 时应用目录优先，且 ANSI 代码页本来就是 936；Wine 默认优先自带 winmm，代码页由 `LC_ALL` 决定，所以 Deck 要 `WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%`。

**为什么引擎是 936 才能用？**
字体方案靠「Big5 字节在 936 下解码成什么码位，就把那个码位画成简体字形」。代码页必须是 936；英文系统需把非 Unicode 程序语言设为简体中文，Deck 用 `LC_ALL=zh_CN.UTF-8` 即可。

**支持中文输入法吗？**
Windows 上已验证微软拼音（单字、词组、退格）：输入 `zhang` 选「张」显示为简体「张」。Deck 上取决于虚拟键盘/输入法的注入方式，未真机验证。

**存档会受影响吗？**
不会，存档格式与位置不变。

---

## 已知限制

- 按钮、标题、章节名等**预渲染位图**仍是原繁体字形。
- 要求 ANSI 代码页 936（简体 Windows 默认；Deck 由 `LC_ALL=zh_CN.UTF-8` 指定）。
- 仅适用于 Steam 繁体中文 32 位版：`San7WPK.exe`（628030）、`San8WPK.exe`（628040）。
- `winmm.dll` 无数字签名，可能被杀软误报。

---

## 版本历史

- **v1.1.0**（2026-12-30）：`winmm.dll` 代理成为唯一方案（Windows 10/11 与 Steam Deck 通用）；删除旧 `San7Kbd.exe` 启动器方式；新增《三國志VIII 威力加強版》支持（同一套文件）；字体更名为 `SanPKCN.ttf`。
- **v1.0.0**（2026-12-27）：首次发布（启动器注入方案，已废弃）。

---

## 声明

- 本仓库与 Release 产物 **不包含任何游戏文件**；请自备正版游戏（Steam AppID 628030 / 628040）。
- 《三國志VII / VIII with 威力加強版》及相关商标、内容版权归 KOEI TECMO GAMES 所有；本项目为非官方的兼容性工具，仅供学习交流使用，不得用于商业用途。
- 代码采用 [Apache-2.0](LICENSE) 许可；字体与字形来源于 Windows 自带字体，其权利归原字体厂商所有。
