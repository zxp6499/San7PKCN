/* winmm_proxy.c —— San7Deck：Steam Deck / Proton(Wine) 用的 San7WPK.exe 代理 winmm.dll (32 位)
 *
 * 作用（与 Windows 版 San7Kbd.exe + San7Kbd.dll 等价，但无需启动器）：
 *   1. 进程启动后由工作线程把同目录的 San7CN.ttf 以 FR_PRIVATE 方式
 *      加载进本进程 —— 界面 Big5 动态文本显示为简体；
 *   2. 后台线程等待 KOEI_SAN7PKWINDOW 出现，对游戏线程挂 WH_CALLWNDPROC 钩子，
 *      并轮询枚举本进程窗口做子类化兜底（两种路径都加临界区，避免重复子类化）；
 *      在窗口过程里把 WM_IME_CHAR 的 GBK 双字节转成对应 Big5 字节对
 *      （张 0xD5C5 -> 張 0xB169），使「登录武将」等处的中文输入按 Big5 存储、
 *      再由重映射字体显示为简体；WM_CHAR 若带 Unicode 字符（虚拟键盘直接注入）
 *      也做同样的转换；
 *   3. winmm 的全部 199 个导出（timeGetTime / mci* / waveOut* / mmio* / ...）
 *      按各自参数个数生成 stdcall 转发桩，调用系统 C:\Windows\System32\winmm.dll，
 *      保证游戏声音与 CD 音轨行为不变（导出数必须完整：启动器/Steam 组件会导入
 *      我们没列出的 winmm 函数，缺一个就会导致加载失败）。
 *
 * 部署（Deck）：winmm.dll + San7CN.ttf 放到游戏目录，Steam 启动选项加
 *   WINEDLLOVERRIDES="winmm=n,b" LC_ALL=zh_CN.UTF-8 %command%
 */

#include <windows.h>
#include <string.h>
#include "s2b_table.h"

#define MAXW 256
#define FR_PRIVATE 0x10

/* TCC 的 winapi 头里没声明这两个（否则会按 cdecl 调用，栈失衡） */
int WINAPI MultiByteToWideChar(UINT CodePage, DWORD dwFlags, LPCSTR lpMultiByteStr, int cbMultiByte,
                               LPWSTR lpWideCharStr, int cchWideChar);
int WINAPI WideCharToMultiByte(UINT CodePage, DWORD dwFlags, LPCWSTR lpWideCharStr, int cchWideChar,
                               LPSTR lpMultiByteStr, int cbMultiByte, LPCSTR lpDefaultChar, LPBOOL lpUsedDefaultChar);

static HINSTANCE g_self = 0;
static CRITICAL_SECTION g_lock;
static int g_lock_init = 0;
static DWORD g_stop = 0;
static HANDLE g_thread = 0;
static HWND g_main = 0;

/* ---------------- 转发到真实 winmm ---------------- */
static HMODULE g_real = 0;
static int g_real_state = 0; /* 0=未尝试 1=成功 -1=失败 */

static HMODULE RealWinmm(void)
{
    char path[MAX_PATH];
    UINT n;
    HMODULE h;
    if (g_real_state) return g_real;
    g_real_state = -1;
    n = GetSystemDirectoryA(path, MAX_PATH);
    if (n == 0 || n > MAX_PATH - 16) return 0;
    strcat(path, "\\winmm.dll");
    h = LoadLibraryA(path);
    if (!h) return 0;
    if (h == (HMODULE)g_self) return 0; /* 万一解析回自己：拒绝，避免递归 */
    g_real = h;
    g_real_state = 1;
    return h;
}

static FARPROC RealProc(const char *name)
{
    HMODULE h = RealWinmm();
    if (!h) return 0;
    return GetProcAddress(h, name);
}

/* ---------------- 字体 ---------------- */
typedef int (WINAPI *PFN_ADD)(LPCSTR, DWORD, PVOID);
typedef BOOL (WINAPI *PFN_REM)(LPCSTR, DWORD, PVOID);
static PFN_ADD g_pAddFont = 0;
static PFN_REM g_pRemFont = 0;
static char g_fontpath[MAX_PATH] = {0};
static int g_fontloaded = 0;

static void LoadPrivateFont(void)
{
    char dir[MAX_PATH];
    HMODULE g;
    char *p;
    DWORD n;
    if (g_fontloaded) return;
    if (!g_pAddFont) {
        g = GetModuleHandleA("gdi32.dll");
        if (!g) g = LoadLibraryA("gdi32.dll"); /* winmm 可能比 gdi32 先加载 */
        if (!g) return;
        g_pAddFont = (PFN_ADD)GetProcAddress(g, "AddFontResourceExA");
        g_pRemFont = (PFN_REM)GetProcAddress(g, "RemoveFontResourceExA");
        if (!g_pAddFont) return;
    }
    n = GetModuleFileNameA(g_self, dir, MAX_PATH);
    if (n == 0 || n >= MAX_PATH) return;
    p = dir + n;
    while (p > dir && *(p - 1) != '\\') p--;
    strcpy(p, "San7CN.ttf");
    if (g_pAddFont(dir, FR_PRIVATE, 0) > 0) {
        strcpy(g_fontpath, dir);
        g_fontloaded = 1;
        return;
    }
    /* 回退：上级目录 ..\San7CN.ttf */
    p = strrchr(dir, '\\');
    if (p) {
        strcpy(p + 1, "..\\San7CN.ttf");
        if (g_pAddFont(dir, FR_PRIVATE, 0) > 0) {
            strcpy(g_fontpath, dir);
            g_fontloaded = 1;
        }
    }
}

/* ---------------- 编码转换 ---------------- */
static int LookupSimp(unsigned int cp, unsigned int *out)
{
    int lo = 0, hi = (int)S2B_N - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >> 1;
        if (g_s2b[mid].s == cp) { *out = g_s2b[mid].b; return 1; }
        if (g_s2b[mid].s < cp) lo = mid + 1; else hi = mid - 1;
    }
    return 0;
}

/* wchar(简体或任意 Unicode 字符) -> 对应 Big5 字节对 */
static int WcToBig5(unsigned int cp, unsigned int *out)
{
    wchar_t wc = (wchar_t)cp;
    char ob[8];
    int m;
    if (LookupSimp(cp, out)) return 1; /* 简体字 -> 重映射字体里的 Big5 码位 */
    m = WideCharToMultiByte(950, 0, &wc, 1, ob, 8, NULL, NULL);
    if (m == 2 && (unsigned char)ob[0] >= 0x81 && (unsigned char)ob[0] <= 0xFE) {
        *out = ((unsigned int)(unsigned char)ob[0] << 8) | (unsigned int)(unsigned char)ob[1];
        return 1;
    }
    return 0;
}

/* GBK 双字节 -> Big5 字节对 */
static int GbkToBig5(unsigned int dbcs, unsigned int *out)
{
    unsigned char in[2];
    wchar_t wc[4];
    int n;
    in[0] = (unsigned char)((dbcs >> 8) & 0xFF);
    in[1] = (unsigned char)(dbcs & 0xFF);
    n = MultiByteToWideChar(936, 0, (const char *)in, 2, wc, 4);
    if (n != 1) return 0;
    return WcToBig5((unsigned int)wc[0], out);
}

/* ---------------- 窗口子类化 ---------------- */
static HWND g_hw[MAXW];
static WNDPROC g_old[MAXW];
static int g_nw = 0;
static HHOOK g_hook = 0;

static WNDPROC OldProcOf(HWND h)
{
    int i;
    WNDPROC r = 0;
    EnterCriticalSection(&g_lock);
    for (i = 0; i < g_nw; i++) if (g_hw[i] == h) { r = g_old[i]; break; }
    LeaveCriticalSection(&g_lock);
    return r;
}

static void RemoveWnd(HWND h)
{
    int i;
    EnterCriticalSection(&g_lock);
    for (i = 0; i < g_nw; i++) {
        if (g_hw[i] == h) {
            g_hw[i] = g_hw[g_nw - 1];
            g_old[i] = g_old[g_nw - 1];
            g_nw--;
            break;
        }
    }
    LeaveCriticalSection(&g_lock);
}

static LRESULT CALLBACK MyWndProc(HWND h, UINT m, WPARAM w, LPARAM l)
{
    WNDPROC op = OldProcOf(h);
    unsigned int v, out = 0;

    if (m == WM_IME_CHAR) {
        v = (unsigned int)w & 0xFFFF;
        if (v >= 0x8100 && v <= 0xFEFF && GbkToBig5(v, &out)) w = (WPARAM)out;
    } else if (m == WM_CHAR) {
        v = (unsigned int)w & 0xFFFF;
        /* Unicode 直接送来的字符（虚拟键盘/非 IME 注入）；不做 GBK 双字节解释，避免重复转换 */
        if (v > 0xFF && WcToBig5(v, &out)) w = (WPARAM)out;
    }
    if (m == WM_NCDESTROY) RemoveWnd(h);
    if (op) return CallWindowProcA(op, h, m, w, l);
    return DefWindowProcA(h, m, w, l);
}

static void EnsureSubclass(HWND w)
{
    int i;
    LONG old;
    DWORD pid = 0;
    if (!w || !g_lock_init) return;
    GetWindowThreadProcessId(w, &pid);
    if (pid != GetCurrentProcessId()) return;
    /* 钩子线程与工作线程可能同时处理同一个窗口：必须加锁，避免重复子类化
       （重复 SetWindowLong 会把 MyWndProc 当成 old proc，造成自递归崩溃） */
    EnterCriticalSection(&g_lock);
    for (i = 0; i < g_nw; i++) if (g_hw[i] == w) { LeaveCriticalSection(&g_lock); return; }
    if (g_nw >= MAXW) {
        int k = 0;
        for (i = 0; i < g_nw; i++) {
            if (IsWindow(g_hw[i])) { g_hw[k] = g_hw[i]; g_old[k] = g_old[i]; k++; }
        }
        g_nw = k;
        if (g_nw >= MAXW) { LeaveCriticalSection(&g_lock); return; }
    }
    old = SetWindowLongA(w, GWL_WNDPROC, (LONG)MyWndProc);
    if (old && old != (LONG)MyWndProc) {
        g_hw[g_nw] = w;
        g_old[g_nw] = (WNDPROC)old;
        g_nw++;
    }
    LeaveCriticalSection(&g_lock);
}

static LRESULT CALLBACK CallWndProc(int nCode, WPARAM wParam, LPARAM lParam)
{
    if (nCode >= 0 && lParam) {
        CWPSTRUCT *c = (CWPSTRUCT *)lParam;
        EnsureSubclass(c->hwnd);
    }
    return CallNextHookEx(NULL, nCode, wParam, lParam);
}

static BOOL CALLBACK EnumChildCb(HWND h, LPARAM l)
{
    (void)l;
    EnsureSubclass(h);
    return TRUE;
}

static BOOL CALLBACK EnumTopCb(HWND h, LPARAM l)
{
    DWORD pid = 0;
    (void)l;
    GetWindowThreadProcessId(h, &pid);
    if (pid == GetCurrentProcessId()) {
        EnsureSubclass(h);
        EnumChildWindows(h, EnumChildCb, 0);
    }
    return TRUE;
}

/* ---------------- 后台线程：加载字体(重试) + 挂钩 + 轮询兜底 ---------------- */
static DWORD WINAPI Worker(LPVOID arg)
{
    int tries = 0;
    (void)arg;
    for (;;) {
        if (g_stop) break;
        Sleep(120);
        if (!g_fontloaded && tries < 100) { tries++; LoadPrivateFont(); }
        EnumWindows(EnumTopCb, 0);
        if (!g_hook) {
            HWND mw = FindWindowA("KOEI_SAN7PKWINDOW", NULL);
            if (mw) {
                DWORD tid = GetWindowThreadProcessId(mw, NULL);
                g_main = mw;
                g_hook = SetWindowsHookExA(4 /*WH_CALLWNDPROC*/, CallWndProc, g_self, tid);
            }
        } else if (g_main && !IsWindow(g_main) && g_nw == 0) {
            break; /* 主窗口已销毁：退出线程，避免卸载期间还在枚举窗口 */
        }
    }
    return 0;
}

BOOL WINAPI DllMain(HINSTANCE hinst, DWORD reason, LPVOID res)
{
    (void)res;
    if (reason == DLL_PROCESS_ATTACH) {
        g_self = hinst;
        g_stop = 0;
        if (!g_lock_init) { InitializeCriticalSection(&g_lock); g_lock_init = 1; }
        /* 不在 DllMain 里 LoadLibrary / 加载字体（处于加载锁内）：全部交给 Worker 线程稍后执行 */
        g_thread = CreateThread(0, 0, Worker, 0, 0, 0);
    } else if (reason == DLL_PROCESS_DETACH) {
        int i;
        g_stop = 1;
        if (g_hook) { UnhookWindowsHookEx(g_hook); g_hook = 0; }
        if (g_lock_init) {
            EnterCriticalSection(&g_lock);
            for (i = 0; i < g_nw; i++) {
                if (g_old[i] && IsWindow(g_hw[i]))
                    SetWindowLongA(g_hw[i], GWL_WNDPROC, (LONG)g_old[i]);
            }
            g_nw = 0;
            LeaveCriticalSection(&g_lock);
        }
        if (g_fontloaded) {
            if (g_pRemFont) g_pRemFont(g_fontpath, FR_PRIVATE, 0);
            g_fontloaded = 0;
        }
    }
    return TRUE;
}

/* ---------------- 转发到系统 winmm 的全部导出 ---------------- */
/* 每个导出都是通用桩：取真实函数地址后直接调用；真实函数按 stdcall 自己清参，
 * 因此不需要知道每个 API 的参数个数。找不到真实函数时什么都不做（返回 0）。 */
#include "winmm_exports.inc"
