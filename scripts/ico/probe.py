import asyncio, json, re
from playwright.async_api import async_playwright
URL="https://www.binance.com/en/activity/trading-competition/Earn-with-SXT-and-ETH"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(locale="en-US")
        caps=[]
        async def on_resp(r):
            if "bapi" in r.url:
                try: body=await r.text()
                except Exception: body=""
                caps.append((r.url,r.status,body))
        pg.on("response",on_resp)
        await pg.goto(URL,wait_until="networkidle",timeout=60000)
        await pg.wait_for_timeout(5000)
        txt=await pg.inner_text("body")
        print("TITLE",await pg.title()); print("URLNOW",pg.url)
        print("BODY",re.sub(r"\s+"," ",txt)[:2500])
        for u,s,body in caps:
            print("API",s,u[:200],len(body), body[:600].replace("\n"," ") if any(k in body for k in ("Earn","SXT","500,000","500000","startTime","endTime")) else "")
        await b.close()
asyncio.run(main())
