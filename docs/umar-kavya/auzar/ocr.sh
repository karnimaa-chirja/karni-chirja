#!/bin/bash
# चित्र -> पंक्तियों के डिब्बे + पढ़त (tsv)
f="$1"; b=$(basename "$f" .jpg); o=/home/claude/kaam/v78/uk/ocr/$b
[ -s "$o.tsv" ] && exit 0
convert "$f" -colorspace Gray -resize 200% -unsharp 0x1 "/tmp/oc_$b.png" 2>/dev/null
OMP_THREAD_LIMIT=1 tesseract "/tmp/oc_$b.png" "$o" -l hin --psm 6 tsv 2>/dev/null
rm -f "/tmp/oc_$b.png"
