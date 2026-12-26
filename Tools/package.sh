# usage: package.sh <run-name> [Development|Shipping]
. "$(dirname "$0")/env.sh"; CFG=${2:-Development}; OUT="$OCT\\Builds\\0.1.0\\$CFG\\$1"
uat -ScriptsForProject="$PROJ" BuildCookRun -project="$PROJ" -noP4 -platform=Win64 -clientconfig=$CFG -build -cook -stage -pak -iostore -compressed -package -archive -archivedirectory="$OUT" -nodebuginfo -utf8output -unattended -NoCodeSign -nocompileeditor -skipbuildeditor
