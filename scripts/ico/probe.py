import urllib.request, re, json, sys, gzip
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"text/html,application/json;q=0.9,*/*;q=0.8","Accept-Language":"en-US,en;q=0.9","Accept-Encoding":"gzip"}
URLS=sys.argv[1:] or """https://cryptorank.io/upcoming-ico
https://cryptorank.io/active-ico
https://cryptorank.io/ico
https://api.cryptorank.io/v0/coins/upcoming-ico
https://api.cryptorank.io/v0/ico/upcoming
https://icodrops.com/
https://icodrops.com/category/active-ico/
https://icodrops.com/active/
https://icodrops.com/upcoming/
https://coinmarketcap.com/ico-calendar/
https://dropstab.com/sales
https://dropstab.com/upcoming-sales
https://dropstab.com/activities
https://coinlist.co/
https://www.coingecko.com/en/ico
https://api.llama.fi/raises
https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=48&pageNo=1&pageSize=5
https://www.gate.com/startup
https://www.bybit.com/en/trade/spot/launchpad
https://www.kucoin.com/spotlight-center
https://legion.cc/
https://www.polkastarter.com/projects
https://daomaker.com/
https://coinmarketcap.com/launchpad/
https://www.bitget.com/launchpad""".split()
for u in URLS:
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25)
        b=r.read()
        if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
        t=b.decode("utf-8","replace")
        nd=re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',t,re.S)
        info=""
        if nd:
            try:
                d=json.loads(nd.group(1)); pp=d.get("props",{}).get("pageProps",{})
                info="NEXT keys="+",".join(list(pp.keys())[:25])
                for k,v in pp.items():
                    s=json.dumps(v)[:600]
                    print("   ",k,len(json.dumps(v)),s)
            except Exception as e: info="NEXT parse err "+str(e)
        else:
            info="no next; title="+(re.search(r"<title>(.*?)</title>",t,re.S).group(1)[:80] if "<title>" in t else "")+" | "+re.sub(r"\s+"," ",t[:300])
        print("OK",r.status,len(t),u,info)
    except Exception as e:
        print("ERR",u,repr(e)[:150])
    sys.stdout.flush()
