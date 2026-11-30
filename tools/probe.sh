#!/usr/bin/env bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
mkdir -p probe
while read -r name url; do
  [ -z "$url" ] && continue
  code=$(curl -sS -L -m 25 -A "$UA" -H "Accept-Language: en-US,en;q=0.9" -o "probe/$name" -w "%{http_code} %{size_download} %{url_effective}" "$url" 2>&1)
  echo "$name $code" | tee -a probe/_status.txt
done < tools/urls.txt
