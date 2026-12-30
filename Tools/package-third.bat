@echo off
rem Builds the playable demo into the Demo folder. Runs at low priority so the PC stays usable.
start "" /low /wait /b cmd /c ""C:\Program Files\Epic Games\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat" BuildCookRun -project="%~dp0..\WrongCaliber.uproject" -noP4 -platform=Win64 -clientconfig=Shipping -nodebuginfo -target=WrongCaliber -build -cook -stage -pak -iostore -compressed -archive -archivedirectory="%~dp0..\DemoCityThird" -utf8output -unattended -nosound > "%~dp0..\Saved\Reports\package.log" 2>&1"
