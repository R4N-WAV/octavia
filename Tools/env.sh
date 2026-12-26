# Source this before any Unreal, compiler or Blender call. Redirects per-user folders for this process tree only.
export OCT='C:\Users\Ran\Desktop\Octavia'; L="$OCT\\Local"
export USERPROFILE="$L\\UserHome" LOCALAPPDATA="$L\\UserHome\\AppData\\Local" APPDATA="$L\\UserHome\\AppData\\Roaming" HOMEDRIVE='C:' HOMEPATH='\Users\Ran\Desktop\Octavia\Local\UserHome'
export TEMP="$L\\Temp" TMP="$L\\Temp" TMPDIR="$L\\Temp" PYTHONDONTWRITEBYTECODE=1
export DOTNET_CLI_HOME="$L\\UserHome" NUGET_PACKAGES="$L\\UserHome\\nuget" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
export uebp_LogFolder="$L\\UATLogs" uebp_FinalLogFolder="$L\\UATLogs" UE_LocalDataCachePath="$L\\DDC"
export BLENDER_USER_RESOURCES="$L\\Blender" BLENDER_USER_CONFIG="$L\\Blender\\config" BLENDER_USER_SCRIPTS="$L\\Blender\\scripts" BLENDER_USER_DATAFILES="$L\\Blender\\datafiles" BLENDER_USER_EXTENSIONS="$L\\Blender\\extensions"
UE='/e/Epic Games/UE_5.9'; PROJ="$OCT\\Repo\\Octavia.uproject"
runue(){ env "UE-LocalDataCachePath=$L\\DDC" "$@"; }
ubt(){ runue cmd.exe //c "$(cygpath -w "$UE/Engine/Build/BatchFiles/Build.bat")" "$@"; }
uat(){ runue cmd.exe //c "$(cygpath -w "$UE/Engine/Build/BatchFiles/RunUAT.bat")" "$@"; }
export UE_SDKS_ROOT="$L\\SDKs"
uecmd(){ runue "$UE/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$PROJ" "$@"; }
BLX='/c/Program Files/Blender Foundation/Blender 5.3/blender.exe'
blend(){ "$BLX" --background --factory-startup --offline-mode --python-exit-code 1 "$@"; }
