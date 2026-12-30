# San7PKCN · 三国志VII with 威力加强版 简体中文化补丁

[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11%20(ACP%20936)-lightgrey)
![Game](https://img.shields.io/badge/game-Steam%20628030-orange)

让 **Steam 版《三國志VII with 威力加強版》（繁体中文）** 在简体 Windows 上 **界面显示简体中文**，并 **修复「登录武将」等场景输入中文变成乱码** 的问题。

> **不改游戏文件 · 不装字体 · 不改系统区域** —— 下载 Release、解压、双击 `San7Kbd.exe` 即可。

---

## 效果预览

| 界面动态文本 → 简体 | 「登錄武將」中文输入 → 正常 |
|:---:|:---:|
| ![剧本说明](docs/scenario.jpg) | ![输入修复](docs/input.jpg) |

| 程序图标（16–256px 七档） |
|:---:|
| ![图标](docs/icon.png) |

> 说明：按钮、章节标题等「预先画好的位图文字」仍是原繁体字形（属于图片，字体无法替换）。

---

## 特性

- **界面简体化**：剧本说明、武将名 / 列传、都市数据、战场说明等全部显示简体，且不修改游戏目录任何文件（Steam 校验不受影响）。
- **输入修复**：在「编辑武将 / 登錄武將」的姓名、字、说明栏里可以用中文输入法正常打字（微软拼音、搜狗等均可，词组、退格正常）。
- **免安装**：启动器把字体以「进程私有（`FR_PRIVATE`）」方式加载进游戏，不写注册表、不复制到系统字体目录、不影响其他程序。
- **自定义图标**：`San7Kbd.exe` 内嵌「简」字印章图标，附独立 `.ico`。
- **干净可控**：关闭游戏启动器自动退出；不残留常驻进程；不碰游戏本体和存档。

---

## 快速使用（推荐）

1. 前往 [Releases](../../releases/latest) 下载 `San7PKCN.zip` 并解压，得到 4 个文件（请放在同一目录）：
   ```
   San7Kbd.exe    启动器（无窗口）
   San7Kbd.dll    输入修复 + 私有字体加载
   San7CN.ttf     重映射简体字体
   San7Kbd.ico    图标资源（可选）
   ```
   （`README.md` 与 `src/` 见本仓库，不在压缩包内。）
2. **双击 `San7Kbd.exe`** —— 它会通过 `steam://rungameid/628030` 启动游戏，并自动挂好钩子。
3. 正常游玩：界面为简体；登录武将时可正常输入中文。

**注意：**

- `San7Kbd.exe`、`San7Kbd.dll`、`San7CN.ttf` **必须在同一目录**，缺字体或 DLL 则不生效。
- 直接从 Steam 启动游戏 = 原版乱码状态（没有私有字体，也没有输入修复）。
- 游戏开着时不要在任务管理器里手动结束那个无窗口的 `San7Kbd.exe`（结束它只会让输入修复失效，不会崩游戏）；关游戏后它会自动退出。
- 也可以**先开游戏、再双击 `San7Kbd.exe`**，同样会挂上去。

### 可选：把字体装到系统

不想每次都用启动器的话，可以单独安装字体（这样「直接从 Steam 启动」也能看到简体界面，但仍**没有**输入修复）：

- 双击 `San7CN.ttf` → 字体查看器点「安装」；或
- 在仓库里运行 `python install.py`（卸载用 `uninstall.py`）。

---

## Steam Deck（SteamOS / Proton）版本

Deck 上不能用 Windows 启动器注入，改用 **`winmm.dll` 代理（32 位）**：放到游戏目录，
`WINEDLLOVERRIDES="winmm=n,b"` 让 Proton 在游戏启动时加载它；它把所有 winmm 调用按原参
转发给系统 winmm（声音/CD 不变），同时把 `San7CN.ttf` 私有加载进游戏并挂窗口钩子修输入。
**不需要装字体、不需要启动器程序。**

1. 在 [Releases](../../releases/latest) 下载 **`San7Deck.zip`** 并解压到 Deck（如 `~/Downloads/San7Deck`）。
2. 桌面模式打开 Konsole：
   ```bash
   cd ~/Downloads/San7Deck
   bash install_deck.sh          # 自动把 winmm.dll + San7CN.ttf 复制进 steamapps/common/San7WPK
   ```
3. 游戏 → 属性 → 通用 → 启动选项，粘贴：
   ```
   WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%
   ```
4. 启动游戏 → 启动器点 **開始遊戲** → 显示模式选 **全螢幕顯示 / 視窗顯示**。

| 启动器（位图仍为繁体，正常） | 登錄武將输入 `zhang` → 张 |
|:---:|:---:|
| ![Deck 启动器](docs/deck_launcher.png) | ![Deck 输入](docs/deck_input.png) |

- `LC_ALL=zh_CN.UTF-8` 是必需的：它决定 Proton 里游戏的 ANSI 代码页是 936（字体映射的前提），与系统语言无关。
- 卸载：`bash install_deck.sh --uninstall`（删掉游戏目录里的两个文件），再清掉启动选项。
- Deck 上的中文输入依赖虚拟键盘/输入法把字符按 `WM_IME_CHAR` 或 Unicode `WM_CHAR` 送进游戏（两种都已处理），
  真机表现以实测为准；英文数字输入不受影响。详见 [`deck/README.md`](deck/README.md)。

---

## 工作原理

### 1. 为什么会乱码

《三國志VII with 威力加強版》是 2000 年代风格的 **ANSI（MBCS）** 程序：

- 文本全部以 **Big5（CP950）** 存储；
- 绘制文本时用 GDI 的 `TextOutA` / `CreateFontIndirectA` 等 A 版接口，字体名是 Big5 编码的 `細明體`；
- 简体中文 Windows 的 ANSI 代码页（ACP）是 **936（GBK）**，GDI 会把 Big5 字节按 GBK 解码 —— 于是全部变成另一批字（乱码），而且系统里通常也没有 `細明體` 这个繁体字体。

### 2. 重映射字体 `San7CN.ttf`

核心思路：**不动游戏，改字体**。

- 游戏请求的字体名是 Big5 字节 `B2 D3 A9 FA C5 E9`（`細明體`），在 CP936 下会被解码成乱码串 `灿` + `U+E80B` + `砰`；
- 我们以系统宋体（SimSun）为字形源，生成一个字体：
  - **字体族名就叫** `灿 U+E80B 砰` → 游戏按名字就能请求到它；
  - **重写 cmap**：对 Big5 标准区全部 19720 个字节对，计算
    `M = CP936(字节对)`、`S = OpenCC 繁→简(CP950(字节对))`，令 `M` 对应 `S` 的字形（共 **13562 条**，447 个极生僻字回退原繁体字形）。
- 于是：游戏字节不变 → GDI 把 Big5 字节解成 `M` → 字体把 `M` 画成简体 `S`。**界面上所有用该字体绘制的文本都变成简体**。

### 3. 输入修复 `San7Kbd.dll`

问题在反方向：输入法提交给窗口的是 **GBK** 字节，游戏却按 Big5 存储。

- 输入法提交汉字时系统向焦点窗口发 `WM_IME_CHAR`，wParam 为 GBK 双字节（`张` = `0xD5C5`）；
- `San7Kbd.dll` 通过 `WH_CALLWNDPROC` 钩子进入游戏进程（32 位），对**游戏自己**的窗口（含子窗口）逐个 `SetWindowLong(GWL_WNDPROC)` 子类化；
- 在窗口过程入口拦截 `WM_IME_CHAR`：
  ```
  wParam(GBK 双字节) → MultiByteToWideChar(936) → 简体 Unicode
      → 查表 s2b_table.h（13181 条：简体码位 → Big5 字节对）
      → 写回 wParam 为 Big5 字节对
  ```
  例如 `0xD5C5`（GBK 张）→ U+5F20 → `0xB169`（Big5「張」）。游戏按 Big5 存下 `B1 69`，再由 `San7CN.ttf` 显示为简体「张」。
- 纯 ASCII（英文、数字）直接放行；映射表查不到的字符回退用 `WideCharToMultiByte(950)`。

### 4. 免安装（进程私有字体）

- `San7Kbd.dll` 在 `DllMain` 中调用 `AddFontResourceExA(同目录\San7CN.ttf, FR_PRIVATE, 0)`：
  只对当前游戏进程生效，不写注册表、不复制文件；
- 启动器以 80ms 轮询游戏窗口、发现后立即挂钩，确保在游戏创建字体句柄之前把字体注册好。

### 5. 图标

- `tools/build_icon.py`：取原版 `San7WPK.exe` 图标（`tools/san7_original.ico`）为底图，左下角叠加红底金边「简」字印章（避开人物与主标题），按 16/24/32/48/64/128/256 分别适配（小尺寸放大角标、1x hinting 渲染保笔画）；
- `tools/apply_icon.py`：用 `UpdateResourceW` 把 `RT_ICON×7 + RT_GROUP_ICON` 写入 `San7Kbd.exe`。

---

## 仓库结构

```
San7PKCN/
├─ San7Kbd.c            启动器源码：Steam 拉起游戏 → 挂钩 → 驻留
├─ hookdll.c            注入 DLL 源码：窗口子类化 + WM_IME_CHAR 转码 + 私有字体加载
├─ s2b_table.h          简→Big5 查表（13181 条，由 gen_s2b.py 生成）
├─ 01_build_font.py     重映射字体生成脚本（产出 San7CN.ttf + mapping.json）
├─ mapping.json         字体映射明细（13562 条）
├─ install.py           可选：把字体安装到系统（也可直接双击 San7CN.ttf 安装）
├─ uninstall.py         可选：卸载系统字体
├─ tools/
│  ├─ gen_s2b.py        mapping.json → s2b_table.h
│  ├─ build_icon.py     生成 San7Kbd.ico（需 tools/san7_original.ico）
│  ├─ apply_icon.py     把 ico 写入 San7Kbd.exe 资源
│  └─ san7_original.ico 从 San7WPK.exe 提取的原版图标
├─ deck/                Steam Deck（SteamOS / Proton）版本
│  ├─ src/winmm_proxy.c       代理 winmm.dll：转发 199 个导出 + 私有字体 + 输入钩子
│  ├─ src/winmm_exports.inc   导出转发桩（由 tools/gen_winmm_exports.py 生成）
│  ├─ src/winmm_protos.json   各导出参数个数（来自 Wine winmm.spec 签名）
│  ├─ src/fix_exports.py      把 TCC 的 `_name@N` 导出名改回 `name`
│  ├─ tools/gen_winmm_exports.py
│  ├─ install_deck.sh         一键安装 / 卸载脚本
│  ├─ build.sh                用 32 位 TCC 重编 winmm.dll
│  └─ README.md               Deck 使用说明
├─ docs/                README 配图
└─ LICENSE              Apache-2.0
```

编译产物（`San7Kbd.exe`、`San7Kbd.dll`、`San7Kbd.ico`）和字体 `San7CN.ttf` **不随仓库提交**，见 [Releases](../../releases/latest)。

---

## 从源码构建

### 1) `San7Kbd.dll` 与 `San7Kbd.exe`

需要 **32 位** 的 C 编译器（游戏是 32 位进程），本项目用 32 位 TCC 0.9.27 编译：

```bat
tcc -shared -o San7Kbd.dll hookdll.c
tcc -mwindows -o San7Kbd.exe San7Kbd.c -luser32 -lshell32 -lkernel32
```

> `hookdll.c` 里 `AddFontResourceExA / RemoveFontResourceExA` 是运行时从 `gdi32.dll` 动态解析的（TCC 的导入库没有这两个符号）。
> `San7Kbd.exe` 需与 `San7Kbd.dll`（以及 `San7CN.ttf`）放在同一目录。

如需重建 `s2b_table.h`：

```bat
python tools\gen_s2b.py mapping.json s2b_table.h
```

### 2) 字体 `San7CN.ttf`

```bat
pip install fonttools opencc
python 01_build_font.py --src C:\Windows\Fonts\simsun.ttc --tag SimSun-remap
```

- 必须在 **Windows** 上运行：脚本用 `MultiByteToWideChar(936 / 950)` 取系统真实的 CP936/CP950 映射（Python 自带解码表与 Windows 的差异会导致映射不符）。
- 默认字形源是系统宋体 `simsun.ttc`；也可以换用「华文楷体」（`--src C:\Windows\Fonts\STKAITI.TTF`），脚本已参数化。
- 产出 `San7CN.ttf`（字体族名为乱码名 `灿 U+E80B 砰`）与 `mapping.json`；同时生成 `s2b_table.h` 所需的映射数据。

### 3) 图标

```bat
python tools\build_icon.py      REM 生成 San7Kbd.ico（输出到仓库根的上一级目录）
python tools\apply_icon.py      REM 把 ico 写入同目录的 San7Kbd.exe
```

---

## 常见问题

**Q：为什么必须以 `San7Kbd.exe` 启动？直接从 Steam 启动不行吗？**
A：不行。字体是「进程私有」加载进游戏的，输入修复更是注入进游戏的钩子；直接由 Steam 启动时两者都不存在。若只想要简体显示、不介意输入问题，可把 `San7CN.ttf` 装到系统（见上）。

**Q：我系统本来就是简体，显示却是乱码；为什么这个补丁不需要改「非 Unicode 程序语言」？**
A：因为补丁在「GBK 解码结果」和「简体字形」之间补了一张映射表，不去改系统区域（改系统区域会影响其他老软件，且仍是繁体）。

**Q：会改存档吗？**
A：不会改存档逻辑。新武将名字在游戏里按 Big5 存储（与繁体原版一致），存档与繁体版互通。

**Q：杀毒软件报毒 / 提示未知发布者？**
A：`San7Kbd.exe`、`San7Kbd.dll` 是自编译、无数字签名的小工具（体积很小，只调用 USER32/KERNEL32/GDI32）。可对照源码自行编译；或给目录加白名单。

**Q：游戏更新后失效？**
A：补丁只依赖窗口类名 `KOEI_SAN7PKWINDOW` 和 `WM_IME_CHAR` 消息，不修改游戏文件；若未来更新改了窗口类名或运行库，需要同步调整 `San7Kbd.c` / `hookdll.c`。

**Q：支持哪些系统？**
A：Windows 10/11 简体中文环境（ANSI 代码页 936）。繁体/日文系统不需要本补丁。

**Q：支持别的版本吗（如 2000 年原版光盘版、Steam 其他区版本）？**
A：只针对 **Steam 版 三國志VII with 威力加強版（AppID 628030）** 测试；窗口类/AppID 不同需要改源码常量自行适配。

---

## 已知限制

- 按钮、章节标题等 **预渲染位图文字** 仍是繁体（无法用字体替换）。
- 需要系统「非 Unicode 程序语言 = 简体中文(中国)」（ACP 936）。
- 极少数没有对应 Big5 码位的简体字会回退成原繁体字形（447 / 13562）。
- 输入法组合过程中的拼音串 / 候选窗由输入法绘制，正常显示；提交后的字符才经过本补丁转码。若某些输入法在特殊模式下改发 `WM_CHAR`，则不会被转换（常规输入法不受影响）。
- 字体/图标字形源自本机 Windows 自带字体（宋体、微软雅黑 Bold、黑体）；`San7CN.ttf` 仅作显示兼容用途，请勿商用。

---

## 版本历史

- **v1.0.0 + Deck 版**（2026-12-30）：新增 `San7Deck.zip`（Steam Deck / Proton 用的 `winmm.dll` 代理方案，免安装字体、免启动器）。
- **v1.0.0**（2026-12-27）：首次发布 —— 重映射字体界面简体化、输入修复、免安装（进程私有字体）、自定义「简」字印章图标。详见 [Releases](../../releases/latest)。

---

## 声明

- 本仓库与 Release 产物 **不包含任何游戏文件**；请自备正版游戏（Steam AppID 628030）。
- 《三國志VII with 威力加強版》及相关商标、内容版权归 KOEI TECMO GAMES 所有；本项目为非官方的兼容性工具，仅供学习交流使用，不得用于商业用途。
- 代码采用 [Apache-2.0](LICENSE) 许可；字体与图标字形来源于 Windows 自带字体，其权利归原字体厂商所有。

---

<details>
<summary><b>English (short)</b></summary>

**San7PKCN** — a Simplified Chinese compatibility patch for *Romance of the Three Kingdoms VII with Power Up Kit* (Steam, AppID 628030, Traditional Chinese edition) on Simplified Chinese Windows (ACP 936).

- **Display fix**: a remapped TrueType font (`San7CN.ttf`) whose family name is the CP936 mojibake of `細明體` and whose cmap maps `CP936(Big5 bytes)` to `OpenCC(t2s(CP950(Big5 bytes)))`, so the game's Big5 text renders as Simplified glyphs without touching any game file.
- **Input fix**: `San7Kbd.dll` (32-bit, `WH_CALLWNDPROC` + window subclassing) converts `WM_IME_CHAR` payloads from GBK to Big5 using a 13,181-entry table (`s2b_table.h`), so Chinese IME input in officers' names works.
- **Zero install**: the DLL privately loads `San7CN.ttf` into the game process via `AddFontResourceExA(..., FR_PRIVATE, ...)`; no registry or system font changes.
- **Launcher**: `San7Kbd.exe` starts the game via `steam://rungameid/628030`, hooks it, and exits when the game exits.

Grab `San7PKCN.zip` from [Releases](../../releases/latest), extract, and double-click `San7Kbd.exe`. Keep `San7Kbd.exe`, `San7Kbd.dll` and `San7CN.ttf` together. Launching the game directly from Steam will *not* apply the fixes.

</details>
