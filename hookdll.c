#include <windows.h>
#include <string.h>
#include "s2b_table.h"

/* San7Kbd.dll —— 注入 San7WPK.exe（32 位），修正「登录武将」等处的文字输入。
 *
 * 原理：
 *   游戏是 ANSI(ACP=936) 程序，文本按 Big5 存储与绘制。中文输入法提交字符时
 *   系统向获得焦点的子窗口发送 WM_IME_CHAR，wParam 为 GBK 双字节（如 张 = 0xD5C5）。
 *   游戏把它当 Big5 解释，存进去的字节不对（显示成别的字）。
 *   本 DLL 借 WH_CALLWNDPROC 钩子进入游戏进程，把游戏线程的窗口逐个子类化，
 *   在窗口过程里把 WM_IME_CHAR 的 wParam 从「GBK 简体字」转成
 *   「对应 Big5 字节对」（如 张 -> 張 = 0xB169），游戏按 Big5 存储后，
 *   再由重映射字体 (San7CN.ttf) 显示为简体字形。
 *   简→Big5 映射表 (s2b_table.h) 由同一份 mapping.json 反向生成。
 */

#define MAXW 256
#define FR_PRIVATE 0x10
static HWND g_hw[MAXW];
static WNDPROC g_old[MAXW];
static int g_nw = 0;

int WINAPI MultiByteToWideChar(UINT CodePage, DWORD dwFlags, LPCSTR lpMultiByteStr, int cbMultiByte,
                               LPWSTR lpWideCharStr, int cchWideChar);
typedef int (WINAPI *PFN_ADD)(LPCSTR, DWORD, PVOID);
typedef BOOL (WINAPI *PFN_REM)(LPCSTR, DWORD, PVOID);
static PFN_ADD g_pAddFont = 0;
static PFN_REM g_pRemFont = 0;

/* 进程私有加载同目录的 San7CN.ttf（不写注册表、不影响系统字体） */
static HINSTANCE g_hinst = 0;
static char g_fontpath[MAX_PATH] = {0};
static int g_fontloaded = 0;

static void LoadPrivateFont(void)
{
    char dir[MAX_PATH];
    HMODULE g;
    char *p;
    DWORD n = GetModuleFileNameA(g_hinst, dir, MAX_PATH);
    if (n == 0 || n >= MAX_PATH) return;
    p = dir + n;
    while (p > dir && *(p - 1) != '\\') p--;
    strcpy(p, "San7CN.ttf");
    if (!g_pAddFont) {
        g = GetModuleHandleA("gdi32.dll");
        if (g) {
            g_pAddFont = (PFN_ADD)GetProcAddress(g, "AddFontResourceExA");
            g_pRemFont = (PFN_REM)GetProcAddress(g, "RemoveFontResourceExA");
        }
        if (!g_pAddFont) return;
    }
    if (g_pAddFont(dir, FR_PRIVATE, 0) > 0) {
        strcpy(g_fontpath, dir);
        g_fontloaded = 1;
        return;
    }
    /* 回退：上级目录 ..\San7CN.ttf */
    p = dir;
    p = strrchr(dir, '\\');
    if (p) { strcpy(p + 1, "..\\San7CN.ttf"); }
    if (g_pAddFont(dir, FR_PRIVATE, 0) > 0) {
        strcpy(g_fontpath, dir);
        g_fontloaded = 1;
    }
}
int WINAPI WideCharToMultiByte(UINT CodePage, DWORD dwFlags, LPCWSTR lpWideCharStr, int cchWideChar,
                               LPSTR lpMultiByteStr, int cbMultiByte, LPCSTR lpDefaultChar, LPBOOL lpUsedDefaultChar);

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

/* WM_IME_CHAR 的 wParam (GBK 双字节) -> 对应 Big5 字节对 */
static int GbkToBig5(unsigned int dbcs, unsigned int *out)
{
    unsigned char in[2];
    wchar_t wc[4];
    char ob[8];
    int n, m;
    unsigned int pair;
    in[0] = (unsigned char)((dbcs >> 8) & 0xFF);
    in[1] = (unsigned char)(dbcs & 0xFF);
    n = MultiByteToWideChar(936, 0, (const char *)in, 2, wc, 4);
    if (n != 1) return 0;
    /* 1) 简体字反查重映射字体里的 Big5 码位 */
    if (LookupSimp((unsigned int)wc[0], &pair)) {
        *out = pair;
        return 1;
    }
    /* 2) 回退：字符本身在 CP950 有映射（未被简化的字） */
    m = WideCharToMultiByte(950, 0, wc, 1, ob, 8, NULL, NULL);
    if (m == 2 && (unsigned char)ob[0] >= 0x81 && (unsigned char)ob[0] <= 0xFE) {
        *out = ((unsigned int)(unsigned char)ob[0] << 8) | (unsigned int)(unsigned char)ob[1];
        return 1;
    }
    return 0;
}

static WNDPROC OldProcOf(HWND h)
{
    int i;
    for (i = 0; i < g_nw; i++) if (g_hw[i] == h) return g_old[i];
    return 0;
}

static LRESULT CALLBACK MyWndProc(HWND h, UINT m, WPARAM w, LPARAM l)
{
    if (m == WM_IME_CHAR) {
        unsigned int v = (unsigned int)w & 0xFFFF;
        unsigned int out = 0;
        if (v >= 0x8100 && v <= 0xFEFF && GbkToBig5(v, &out)) {
            w = (WPARAM)out;
        }
    }
    {
        WNDPROC op = OldProcOf(h);
        if (op) return CallWindowProcA(op, h, m, w, l);
    }
    return DefWindowProcA(h, m, w, l);
}

static void EnsureSubclass(HWND w)
{
    int i;
    LONG old;
    DWORD pid = 0;
    if (!w) return;
    /* 只处理本进程（游戏）自己的窗口：CALLWNDPROC 也会看到游戏线程发给其他进程窗口的消息 */
    GetWindowThreadProcessId(w, &pid);
    if (pid != GetCurrentProcessId()) return;
    for (i = 0; i < g_nw; i++) if (g_hw[i] == w) return;
    if (g_nw >= MAXW) return;
    old = SetWindowLongA(w, GWL_WNDPROC, (LONG)MyWndProc);
    if (old) {
        g_hw[g_nw] = w;
        g_old[g_nw] = (WNDPROC)old;
        g_nw++;
    }
}

BOOL WINAPI DllMain(HINSTANCE hinst, DWORD reason, LPVOID res)
{
    if (reason == DLL_PROCESS_ATTACH) {
        g_hinst = hinst;
        LoadPrivateFont();
    }
    if (reason == DLL_PROCESS_DETACH) {
        if (g_fontloaded) {
            if (g_pRemFont) g_pRemFont(g_fontpath, FR_PRIVATE, 0);
            g_fontloaded = 0;
        }
        int i;
        for (i = 0; i < g_nw; i++) {
            if (g_old[i]) SetWindowLongA(g_hw[i], GWL_WNDPROC, (LONG)g_old[i]);
        }
        g_nw = 0;
    }
    return TRUE;
}

__declspec(dllexport) LRESULT CALLBACK CallWndProc(int nCode, WPARAM wParam, LPARAM lParam)
{
    if (nCode >= 0 && lParam) {
        CWPSTRUCT *c = (CWPSTRUCT *)lParam;
        EnsureSubclass(c->hwnd);
    }
    return CallNextHookEx(NULL, nCode, wParam, lParam);
}
