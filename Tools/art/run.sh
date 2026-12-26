# run.sh <script.py> [args]: run a Blender art script and show only what matters
. "$(dirname "$0")/../env.sh"; s=$1; shift; blend -P "$OCT\\Repo\\Tools\\art\\$s" -- "$@" 2>&1 | grep -vE 'EnvSamplerTex|^FBX|^$|Blender (5|quit)|DeprecationWarning|^  m' | grep -E 'PERSON|ANIMAL|ANIM |EXPORT|SOUND|Error|error|line [0-9]|Saved|Exception|^    ' | cut -c1-300 | tail -${TAILN:-25}
