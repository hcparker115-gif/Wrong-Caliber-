#!/bin/bash
# the drawn towns into the project:  towns.sh [C1 C2 ...] [force]
cd "$(dirname "$0")/.."; R=$(cygpath -m "$PWD"); WC_IMPORT="$*" nice -n 10 "/c/Program Files/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$R/WrongCaliber.uproject" -ExecutePythonScript="$R/Tools/import_cities.py" -unattended -nosplash -nosound -RenderOffscreen -stdout -FullStdOutLogOutput > Saved/Reports/towns.log 2>&1
grep -E "WCIMPORT|LogPython: Error|error X|Failed to compile" Saved/Reports/towns.log | sed 's/.*WCIMPORT //' | cut -c1-300
