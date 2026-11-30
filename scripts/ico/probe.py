import urllib.request, json, gzip, re, html
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36","Accept":"text/html,application/json,*/*","Accept-Encoding":"gzip","Accept-Language":"en","Content-Type":"application/json","clienttype":"web","lang":"en"}
def get(u,data=None):
    r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return b.decode("utf-8","replace")
for ch in ["binance_announcements","binance","BinanceUkrainian","binance_ukraine","BinanceUkraine","binanceexchange","binance_earn","BinanceWallet","Binance_Alpha","binancesquare","BinanceAfrica"]:
    try:
        t=get("https://t.me/s/"+ch)
        posts=t.count("tgme_widget_message_wrap"); title=re.search(r"<title>(.*?)</title>",t,re.S).group(1)
        dts=re.findall(r'datetime="([^"]+)"',t)
        print("TG",ch,posts,title[:60],dts[:1],dts[-1:])
        for m in re.finditer(r'(?s)<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>',t):
            x=html.unescape(re.sub(r"<[^>]+>"," ",m.group(1)))
            if re.search(r"SXT|trading.competition|activity/",x+m.group(1)): print("   HIT",re.sub(r"\s+"," ",x)[:300], re.findall(r'href="([^"]+)"',m.group(1))[:3])
    except Exception as e: print("ERR",ch,repr(e)[:100])
# Binance Square official profile feed guesses
for u,d in [("https://www.binance.com/bapi/composite/v1/friendly/pgc/content/queryUserProfilePageContentsWithFilter?targetSquareUid=binance&timeOffset=-1&filterType=ALL",None),
            ("https://www.binance.com/bapi/composite/v2/public/pgc/openApi/content/list?username=Binance&pageIndex=1&pageSize=20",None),
            ("https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=2&pageNo=1&pageSize=20",None),
            ("https://www.binance.com/bapi/composite/v1/public/cms/article/catalog/list/query?catalogId=93&pageNo=1&pageSize=50",None),
            ("https://www.binance.com/bapi/composite/v1/public/market/notice/get?page=1&rows=20",None),
            ("https://www.binance.com/bapi/apex/v1/public/apex/cms/article/list/query?type=1&pageNo=1&pageSize=20",None)]:
    try:
        t=get(u,d); print("API",u[:110],len(t),t[:300].replace("\n"," "))
        if "SXT" in t: print("   SXT!", t[max(0,t.find("SXT")-300):t.find("SXT")+300])
    except Exception as e: print("ERRAPI",u[:110],repr(e)[:100])
