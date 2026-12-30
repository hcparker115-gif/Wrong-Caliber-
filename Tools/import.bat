@echo off
rem Imports new art. "import.bat force Name" redoes one asset.
python "%~dp0pack_masks.py"
python "%~dp0paint_masks.py"
set WC_IMPORT=%*
"C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%~dp0..\WrongCaliber.uproject" -ExecutePythonScript="%~dp0import_art.py" -unattended -nosplash -nosound -RenderOffscreen -stdout -FullStdOutLogOutput
