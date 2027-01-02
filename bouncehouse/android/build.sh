#!/bin/bash
# Builds the Android app: android/build.sh <out.apk> [debug]
# Needs ANDROID_HOME with platforms;android-35 and build-tools;35.0.0, a JDK, and a signing key:
#   KEYSTORE=<file> KEYPASS=<password>. Updates only install over an app signed with the same key. Never commit the key.
set -euo pipefail
OUT=$(realpath -m "$1"); mkdir -p "$(dirname "$OUT")"; DBG=${2:-}; A=$(cd "$(dirname "$0")" && pwd); R=$(dirname "$A"); T=$ANDROID_HOME/build-tools/35.0.0; J=$ANDROID_HOME/platforms/android-35/android.jar; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
mkdir -p "$W/assets/web" "$W/c" "$W/d"
cp -r "$R"/{css,data,js,models,sounds,index.html} "$W/assets/web/"; cp "$A/native.js" "$W/assets/web/js/"; cp -r "$A/fonts" "$W/assets/web/"
python3 - "$W/assets/web" <<'P'
import sys,re,pathlib
r=pathlib.Path(sys.argv[1]); p=r/'index.html'; s=p.read_text()
s,n=re.subn(r'<link rel="preconnect"[^>]*>\n',"",s); s,m=re.subn(r'<link rel="stylesheet" href="https://fonts[^>]*>','<link rel="stylesheet" href="fonts/fonts.css">',s); a='<script src="js/app.js"></script>\n'
assert n==1 and m==1 and s.count(a)==1; s=s.replace(a,a+'<script src="js/native.js"></script>\n'); assert 'https://' not in re.sub(r'content="[^"]*"','',s); p.write_text(s)
(r/'fonts/fonts.css').write_text("@font-face{font-family:Figtree;src:url(figtree-latin-wght-normal.woff2) format('woff2');font-weight:300 900;font-display:block}\n@font-face{font-family:Gabarito;src:url(gabarito-latin-wght-normal.woff2) format('woff2');font-weight:400 900;font-display:block}\n")
P
V=$(($(date +%s) / 60)); N=$(date -u +%Y.%m.%d) # the number only has to go up every time
"$T/aapt2" compile --dir "$A/res" -o "$W/res.zip"
"$T/aapt2" link -o "$W/a.apk" -I "$J" --manifest "$A/AndroidManifest.xml" -A "$W/assets" --min-sdk-version 29 --target-sdk-version 34 --version-code "$V" --version-name "$N" -0 bin -0 mp3 -0 onnx -0 woff2 ${DBG:+--debug-mode} "$W/res.zip"
javac -nowarn -source 11 -target 11 -cp "$J" -d "$W/c" $(find "$A/src" -name '*.java') 2>&1 | grep -v "^Picked up\|^warning\|^Note\|^[0-9]* warning" || true
"$T/d8" --release --min-api 29 --lib "$J" --output "$W/d" $(find "$W/c" -name '*.class') 2>&1 | grep -v "^Picked up" || true
(cd "$W/d" && zip -q "$W/a.apk" classes.dex); "$T/zipalign" -f 4 "$W/a.apk" "$W/b.apk"
"$T/apksigner" sign --ks "$KEYSTORE" --ks-pass env:KEYPASS --out "$OUT" "$W/b.apk" 2>&1 | grep -v "^Picked up" || true
"$T/apksigner" verify "$OUT" 2>/dev/null && ls -la "$OUT"
