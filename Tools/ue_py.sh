#!/bin/bash
# run a python file inside a hidden editor; prints lines containing QQ
cd "$(dirname "$0")/.."; "/c/Program Files/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$(cygpath -w "$PWD/WrongCaliber.uproject")" -ExecutePythonScript="$(cygpath -w "$1")" -unattended -nosplash -nosound -RenderOffscreen -stdout -FullStdOutLogOutput 2>&1 | grep -E "LogPython.*(QQ|Error)" | grep -v LogInit | sed 's/.*LogPython: //' | cut -c1-900
