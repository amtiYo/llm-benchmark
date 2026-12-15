#!/bin/bash
# Finish a local, ad hoc signed build without an Apple developer account.
set -eo pipefail
cd "$(dirname "$0")/.."
staged="$PWD/Saved/StagedBuilds/Mac/Breakwater.app"
app="$PWD/Breakwater.app"
if [[ ! -x "$staged/Contents/MacOS/Breakwater" ]]; then
    echo "Missing staged Mac game at $staged" >&2
    exit 1
fi
if [[ -d "$app" ]]; then
    mkdir -p Saved/Previous
    mv "$app" "Saved/Previous/Breakwater-$(date +%Y%m%d-%H%M%S).app"
fi
ditto "$staged" "$app"
plist="$app/Contents/Info.plist"
cp Build/Mac/Application.icns "$app/Contents/Resources/Application.icns"
/usr/libexec/PlistBuddy -c 'Delete CFBundleIconName' "$plist" 2>/dev/null || true
plutil -replace CFBundleIconFile -string Application.icns "$plist"
plutil -replace CFBundleIdentifier -string local.breakwater.solo "$plist"
plutil -replace CFBundleShortVersionString -string 1.0 "$plist"
codesign --force --sign - --timestamp=none "$app"
touch Build/Mac/packaged.stamp
