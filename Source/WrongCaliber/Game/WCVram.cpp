// How much graphics memory Windows lets us have, and how much we use. Kept on its own because of the Windows headers.
#include "CoreMinimal.h"
#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include <dxgi1_4.h>
#include "Windows/HideWindowsPlatformTypes.h"
#endif
FString WCVram()
{
#if PLATFORM_WINDOWS
	static IDXGIAdapter3* A = nullptr; static bool bTried = false;
	if (!bTried) { bTried = true; IDXGIFactory1* F = nullptr; if (SUCCEEDED(CreateDXGIFactory1(__uuidof(IDXGIFactory1), (void**)&F))) { IDXGIAdapter1* B = nullptr; if (SUCCEEDED(F->EnumAdapters1(0, &B))) { B->QueryInterface(__uuidof(IDXGIAdapter3), (void**)&A); B->Release(); } F->Release(); } }
	if (A) { DXGI_QUERY_VIDEO_MEMORY_INFO L = {}, N = {}; A->QueryVideoMemoryInfo(0, DXGI_MEMORY_SEGMENT_GROUP_LOCAL, &L); A->QueryVideoMemoryInfo(0, DXGI_MEMORY_SEGMENT_GROUP_NON_LOCAL, &N); return FString::Printf(TEXT("vram %llu of %llu MB, shared %llu"), L.CurrentUsage >> 20, L.Budget >> 20, N.CurrentUsage >> 20); }
#endif
	return TEXT("vram ?");
}
