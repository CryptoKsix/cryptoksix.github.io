import urllib.request, re, html
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36","Accept-Language":"en"}
GW=re.compile(r"giveaway|give away|airdrop|win\b|winners?|lucky|red packet|reward|prize|quiz|contest|share \$|USDT|retweet|comment|tag \d|first \d+",re.I)
chs="""binance_announcements Binance_Ukrainian binance_russian BinanceUkr
Bybit_Announcements BybitEnglish Bybit_Official bybit_news BybitUkraine Bybit_Ukraine bybitukrainian
OKXAnnouncements OKXOfficial_English okx okx_ua OKXUkraine OKX_Ukrainian
BitgetAnnouncements Bitget_Announcements bitget_global BitgetGlobal bitget_ukraine Bitget_Ukrainian bitgetukraine
Kucoin_News KuCoin_Announcements kucoin_exchange KuCoinUkraine kucoin_ukraine Kucoin_Ukrainian
gateio_ann Gateio_Announcements gate_io gateio gateio_en GateUkraine gateio_ukraine
BingXAnnouncement BingX_Announcements BingXOfficial bingx_ukraine BingXUkraine
WhiteBIT whitebit_ua WhiteBIT_ukr MEXC_English""".split()
for ch in chs:
    try:
        t=urllib.request.urlopen(urllib.request.Request("https://t.me/s/"+ch,headers=UA),timeout=20).read().decode("utf-8","replace")
        posts=re.findall(r'(?s)<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>',t)
        dts=re.findall(r'datetime="([^"]+)"',t)
        if not posts: print("NONE",ch); continue
        gw=[re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",p)))[:140] for p in posts if re.search(r"giveaway|give away|lucky|red packet|winners?\b|quiz|contest|retweet",re.sub(r"<[^>]+>"," ",p),re.I)]
        print("CH",ch,len(posts),dts[0][:10] if dts else "",dts[-1][:10] if dts else "", "gw",len(gw))
        for g in gw[:4]: print("    ",g)
    except Exception as e: print("ERR",ch,repr(e)[:80])
