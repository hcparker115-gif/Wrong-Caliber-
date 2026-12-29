#!/bin/bash
# Watches the PC during unattended work. Logs once a minute; exits with a reason (so the session is woken) when something is pushed too hard.
# Limits: GPU 83 C, free RAM 2.5 GB, free disk 60 GB, 3 copies of the game. Needs 3 bad readings in a row, except too many game copies.
cd "$(dirname "$0")"; LOG=pcguard.log; bad=0
while true; do
  IFS=, read -r t u m p < <(nvidia-smi --query-gpu=temperature.gpu,utilization.gpu,memory.used,power.draw --format=csv,noheader,nounits)
  ram=$(awk '/MemFree/{print int($2/1024)}' /proc/meminfo); disk=$(df -BG /c | awk 'NR==2{print int($4)}')
  n=$(tasklist //FO CSV //NH 2>/dev/null | grep -ciE '"(WrongCaliber[^"]*|UnrealEditor|UnrealEditor-Cmd)\.exe"')
  echo "$(date +%T) gpu ${t}C ${u}% ${m}MB ${p}W | ram free ${ram}MB | disk free ${disk}GB | game copies $n" >> $LOG
  [ "$n" -gt 3 ] && { echo "ALERT $n game copies running"; exit 3; }
  if [ "${t%.*}" -ge 83 ] || [ "$ram" -lt 2500 ] || [ "$disk" -lt 60 ]; then bad=$((bad+1)); else bad=0; fi
  [ $bad -ge 3 ] && { echo "ALERT"; tail -3 $LOG; exit 2; }
  sleep 60
done
