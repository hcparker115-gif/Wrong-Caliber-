@echo off
rem Compiles the game. "build.bat" = editor, "build.bat game" = standalone.
set T=WrongCaliberEditor
if "%1"=="game" set T=WrongCaliber
call "C:\Program Files\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat" %T% Win64 Development "%~dp0..\WrongCaliber.uproject" -waitmutex -NoHotReload
