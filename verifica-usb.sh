#!/bin/bash
# Registra, a cada partida, a velocidade USB do disco montado em /srv/arquivos.
LOG=/var/lib/verifica-usb.log
for i in $(seq 1 90); do mountpoint -q /srv/arquivos && break; sleep 10; done
dev=$(findmnt -n -o SOURCE /srv/arquivos 2>/dev/null)
if [ -z "$dev" ]; then
  echo "$(date '+%F %T') DISCO NAO MONTADO" >> "$LOG"; exit 0
fi
nome=$(basename "$dev" | sed 's/[0-9]*$//')
d=$(readlink -f "/sys/block/$nome")
while [ "$d" != "/" ] && [ ! -f "$d/speed" ]; do d=$(dirname "$d"); done
vel=$(cat "$d/speed" 2>/dev/null)
erros=$(dmesg | grep -c "error -71")
temp=$(( $(cat /sys/class/thermal/thermal_zone0/temp) / 1000 ))
aviso=""
[ "$vel" != "480" ] && aviso=" <<< LENTO (esperado 480)"
echo "$(date '+%F %T') disco=$dev usb=${vel}Mbps erros71=$erros temp=${temp}C$aviso" >> "$LOG"
tail -n 200 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
