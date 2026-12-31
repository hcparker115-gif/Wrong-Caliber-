#!/bin/bash
# the outfits into the project:  hero.sh [tex] [mat] [mesh] [anim] [force] [part names]
cd "$(dirname "$0")/.."; python Tools/pack_hero.py; R=$(cygpath -m "$PWD"); WC_IMPORT="$*" nice -n 10 "/c/Program Files/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$R/WrongCaliber.uproject" -ExecutePythonScript="$R/Tools/import_hero.py" -unattended -nosplash -nosound -RenderOffscreen -stdout -FullStdOutLogOutput > Saved/Reports/hero.log 2>&1
grep -E "WCIMPORT|LogPython: Error|error X|Failed to compile" Saved/Reports/hero.log | sed 's/.*WCIMPORT //' | cut -c1-400
