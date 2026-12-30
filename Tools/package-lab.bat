@echo off
rem A private test copy: code only, reuses the last cook. Runs at low priority so the PC stays usable.
start "" /low /wait /b cmd /c ""C:\Program Files\Epic Games\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%~dp0..\WrongCaliber.uproject" -noP4 -platform=Win64 -clientconfig=Shipping -nodebuginfo -target=WrongCaliber -build -skipcook -stage -pak -iostore -compressed -archive -archivedirectory="%~dp0..\DemoLab" -utf8output -unattended -nosound > "%~dp0..\Saved\Reports\package-lab.log" 2>&1"
