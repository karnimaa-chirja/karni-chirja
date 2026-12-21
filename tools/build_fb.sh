#!/bin/sh
# Firebase SDK को एक फ़ाइल में बाँधो: src/vendor/fb.js (सिर्फ़ SDK बदलने पर चलाना). ज़रूरत: npm i firebase@11 esbuild (किसी भी फ़ोल्डर में, NODE_PATH से)
set -e
D=${FBDIR:-/tmp/fbb}
cd "$(dirname "$0")/.."
cp src/fb/entry.js "$D/entry.js" && (cd "$D" && ./node_modules/.bin/esbuild entry.js --bundle --minify --format=iife --target=es2018 --outfile="$OLDPWD/src/vendor/fb.js" --log-level=warning)
ls -la src/vendor/fb.js
