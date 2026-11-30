import urllib.request, json, gzip, re
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36","Accept":"text/html,*/*","Accept-Encoding":"gzip","Accept-Language":"en"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return b.decode("utf-8","replace")
for u in ["https://www.binance.com/en/activity/trading-competition/Earn-with-SXT-and-ETH","https://www.binance.com/en/activity/trading-competition"]:
    try:
        t=get(u); print("OK",u,len(t), re.search(r"<title>(.*?)</title>",t,re.S).group(1) if "<title>" in t else "")
        for m in re.finditer(r'<script[^>]*id="([^"]+)"[^>]*>(.{0,200})',t): print("  SCRIPT",m.group(1),len(m.group(2)))
        for k in ["startTime","endTime","SXT","resourceId","competition","rewardPool","activityName"]:
            i=t.find(k); print("  ",k,i, re.sub(r"\s+"," ",t[max(0,i-150):i+300]) if i>=0 else "")
        urls=sorted(set(re.findall(r'/(?:en/)?activity/trading-competition/([A-Za-z0-9_-]+)',t)))
        print("  COMPS",len(urls),urls[:80])
        apis=sorted(set(re.findall(r'(/bapi/[a-z0-9/_-]+)',t)))
        print("  APIS",apis[:60])
    except Exception as e: print("ERR",u,repr(e)[:200])
