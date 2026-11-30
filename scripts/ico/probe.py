import asyncio, json, re
from playwright.async_api import async_playwright
URLS=["https://www.binance.com/en/activity","https://www.binance.com/en/activity/trading-competition","https://www.binance.com/en/earn","https://www.binance.com/en/rewards-hub"]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for URL in URLS:
            pg=await b.new_page(locale="en-US"); caps=[]
            async def on_resp(r, caps=caps):
                if "bapi" in r.url and "saasexch" not in r.url:
                    try: body=await r.text()
                    except Exception: body=""
                    caps.append((r.url,r.status,body))
            pg.on("response",on_resp)
            try:
                await pg.goto(URL,wait_until="networkidle",timeout=60000); await pg.wait_for_timeout(4000)
                html=await pg.content()
                links=sorted(set(re.findall(r'/activity/trading-competition/[A-Za-z0-9_\-/]+',html)))
                print("PAGE",URL,"->",pg.url,await pg.title(),"links",len(links),links[:60])
                print("  TXT",re.sub(r"\s+"," ",await pg.inner_text("body"))[:1200])
                for u,s,body in caps:
                    if re.search(r"trading-competition|activityName|resourceId|endTime|campaign",body,re.I) and len(body)>300:
                        print("  API",s,u[:220],len(body),body[:900].replace("\n"," "))
            except Exception as e: print("ERR",URL,repr(e)[:200])
            await pg.close()
        await b.close()
asyncio.run(main())
