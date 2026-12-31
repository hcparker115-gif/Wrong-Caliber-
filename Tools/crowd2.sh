#!/bin/bash
# the last shift into the project:  crowd2.sh [Rail Docker ...] [force]
cd "$(dirname "$0")/.."; R=$(cygpath -m "$PWD"); WC_IMPORT="$*" nice -n 10 "/c/Program Files/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$R/WrongCaliber.uproject" -ExecutePythonScript="$R/Tools/import_crowd2.py" -unattended -nosplash -nosound -RenderOffscreen -stdout -FullStdOutLogOutput > Saved/Reports/crowd2.log 2>&1
grep -E "WCIMPORT|LogPython: Error|error X|Failed to compile" Saved/Reports/crowd2.log | sed 's/.*WCIMPORT //' | cut -c1-300
