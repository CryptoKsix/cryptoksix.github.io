#!/usr/bin/env bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
mkdir -p probe; i=0
while read -r url; do
  [ -z "$url" ] && continue; i=$((i+1))
  code=$(curl -sS -L -m 25 -A "$UA" -H "Accept-Language: en-US,en;q=0.9" -o "probe/$i.out" -w "%{http_code} %{size_download} %{url_effective}" "$url" 2>&1)
  echo "##### [$i] $url"; echo "-> $code"; head -c 600 "probe/$i.out" | tr '\n' ' '; echo; echo
done < tools/urls.txt
