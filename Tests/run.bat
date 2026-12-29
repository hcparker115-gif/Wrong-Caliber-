@echo off
rem Compiles and runs the rules and pacing test. No Unreal needed.
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d "%~dp0"
if not exist out mkdir out
cl /nologo /std:c++20 /O2 /EHsc /W4 pacing.cpp /Fo:out\ /Fe:out\pacing.exe && out\pacing.exe
