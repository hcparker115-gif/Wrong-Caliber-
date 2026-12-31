#!/bin/bash
cd "$(dirname "$0")/.."; [ -f Intermediate/PackedExtras/T_EX_Foil_RM.png ] || python Tools/import_extras.py pack; R=$(cygpath -m "$PWD"); WC_IMPORT="$*" nice -n 10 "/c/Program Files/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$R/WrongCaliber.uproject" -ExecutePythonScript="$R/Tools/import_extras.py" -unattended -nosplash -nosound -RenderOffscreen -stdout -FullStdOutLogOutput > Saved/Reports/extras.log 2>&1
grep -E "WCIMPORT|LogPython: Error|Failed to compile" Saved/Reports/extras.log | sed 's/.*WCIMPORT //' | cut -c1-400
