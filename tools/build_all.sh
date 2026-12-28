#!/bin/sh
# Rebuild the Persian fonts, the Java glyph map and run the checks.
# Needs: python3 with Pillow, uharfbuzz and freetype-py; a JDK for the test.
#
# This script expects the layout of the full project (fonts/ and out/
# folders, and phone/gadgetbridge and phone/test). Adapt the paths if you
# use it elsewhere.
set -e
cd "$(dirname "$0")/.."

: "${JAVA_HOME:=}"
JAVAC="${JAVAC:-${JAVA_HOME:+$JAVA_HOME/bin/}javac}"
JAVA="${JAVA:-${JAVA_HOME:+$JAVA_HOME/bin/}java}"

echo "== fonts =="
python3 tools/persian_font.py build fonts/Vazirmatn-Medium.ttf \
    --variant forms --out out/persian-fixed.ft --map out/map_forms.json
python3 tools/persian_font.py build fonts/Vazirmatn-Medium.ttf \
    --variant fallback2byte --out out/persian-fallback.ft --map out/map_fallback.json

echo "== format check =="
python3 tools/mbfont.py roundtrip out/persian-fixed.ft
python3 tools/mbfont.py roundtrip out/persian-fallback.ft

echo "== java map =="
python3 tools/javamap.py --forms out/map_forms.json --fallback out/map_fallback.json \
    --out phone/gadgetbridge/app/src/main/java/nodomain/freeyourgadget/gadgetbridge/util/persian/PersianGlyphMap.java

echo "== test =="
rm -rf build/test && mkdir -p build/test
$JAVAC -d build/test \
    phone/gadgetbridge/app/src/main/java/nodomain/freeyourgadget/gadgetbridge/util/persian/*.java \
    phone/test/PersianTextTest.java
$JAVA -cp build/test PersianTextTest

echo "== ok =="
