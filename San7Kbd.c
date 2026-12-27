#include <windows.h>
#include <stdio.h>
#include <string.h>

/* San7Kbd.exe —— 三国志7简体化辅助启动器（32 位）
 * 作用：确保游戏在运行（未运行则通过 Steam 启动），然后向游戏主线程挂上
 *       San7Kbd.dll 钩子，使「登录武将」等处输入的文字按 Big5 存储、正常显示。
 * 用法：双击即可。游戏退出后本程序自动退出；播放期间请勿手动结束它
 *       （结束它则输入修复失效，需重新运行）。
 */

int WINAPI WinMain(HINSTANCE hInst, HINSTANCE hPrev, LPSTR cmd, int show)
{
    char dllpath[MAX_PATH];
    char *p;
    HWND h;
    DWORD tid;
    HINSTANCE hi;
    HOOKPROC proc;
    HHOOK hk;
    MSG msg;
    int i;

    GetModuleFileNameA(hInst, dllpath, MAX_PATH);
    p = strrchr(dllpath, '\\');
    if (p) *(p + 1) = 0; else dllpath[0] = 0;
    strcat(dllpath, "San7Kbd.dll");

    h = FindWindowA("KOEI_SAN7PKWINDOW", NULL);
    if (!h) {
        ShellExecuteA(NULL, "open", "steam://rungameid/628030", NULL, NULL, SW_SHOWNORMAL);
        for (i = 0; i < 480; i++) {          /* 最多等 4 分钟 */
            Sleep(80);
            h = FindWindowA("KOEI_SAN7PKWINDOW", NULL);
            if (h) break;
        }
    }
    if (!h) return 1;
    Sleep(30);

    tid = GetWindowThreadProcessId(h, NULL);
    hi = LoadLibraryA(dllpath);
    if (!hi) {
        MessageBoxA(NULL, "无法加载 San7Kbd.dll（请确认与 San7Kbd.exe 在同一目录）", "三国志7 简体输入", MB_ICONERROR);
        return 2;
    }
    proc = (HOOKPROC)GetProcAddress(hi, "_CallWndProc@12");
    if (!proc) proc = (HOOKPROC)GetProcAddress(hi, "CallWndProc");
    if (!proc) return 3;
    hk = SetWindowsHookExA(4 /*WH_CALLWNDPROC*/, proc, hi, tid);
    if (!hk) {
        MessageBoxA(NULL, "挂钩游戏失败（请确认游戏进程与启动器位数一致）", "三国志7 简体输入", MB_ICONERROR);
        return 4;
    }

    while (IsWindow(h)) {
        while (PeekMessageA(&msg, NULL, 0, 0, PM_REMOVE)) {
            TranslateMessage(&msg);
            DispatchMessageA(&msg);
        }
        Sleep(50);
    }
    UnhookWindowsHookEx(hk);
    return 0;
}
