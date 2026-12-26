# run.sh script.py [tag]: run an editor Python script head-less; prints the script's own log, then any errors
. "$(dirname "$0")/../env.sh"; n=${2:-$(basename $1 .py)}; T=/c/Users/Ran/Desktop/Octavia/Local/Temp; rm -f $T/oct_$n.txt; export OCT_LOG=$n
uecmd -run=pythonscript "-script=$OCT\\Repo\\Tools\\ue\\$1" -unattended -nosplash $( [ -n "$GPU" ] || echo -nullrhi ) -stdout -NoLogTimes -AllowCommandletRendering > "$T/ue_$n.txt" 2>&1
cat $T/oct_$n.txt 2>/dev/null | cut -c1-${W:-170} | tail -${MAXL:-60}
grep -E '^(Error|LogPython: Error)|Fatal|Unhandled|LogFbx: Error|LogGroom.*(Error|Warning)|error:' "$T/ue_$n.txt" | cut -c1-260 | sort -u | head -14
