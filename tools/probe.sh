#!/usr/bin/env bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
mkdir -p probe
while read -r name url; do
  [ -z "$url" ] && continue
  code=$(curl -sS -L -m 25 -A "$UA" -H "Accept-Language: en-US,en;q=0.9" -o "probe/$name" -w "%{http_code} %{size_download} %{url_effective}" "$url" 2>&1)
  echo "$name $code" | tee -a probe/_status.txt
done < tools/urls.txt
pip -q install websockets >/dev/null 2>&1
timeout 40 python3 - <<'PY' > probe/gate_ws 2>&1
import asyncio,json,time,websockets
async def main():
    async with websockets.connect("wss://api.gateio.ws/ws/v4/ann") as ws:
        await ws.send(json.dumps({"time":int(time.time()),"channel":"announcement.summary_all","event":"subscribe","payload":["en"]}))
        try:
            while True:
                print(await asyncio.wait_for(ws.recv(),30))
        except Exception as e: print("END",repr(e))
asyncio.run(main())
PY
