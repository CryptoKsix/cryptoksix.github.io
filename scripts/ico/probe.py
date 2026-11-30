import urllib.request, re, json, sys, gzip, collections
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"text/html,application/json;q=0.9,*/*;q=0.8","Accept-Language":"en-US,en;q=0.9","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return b.decode("utf-8","replace")
t=get("https://icodrops.com/")
t=re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>","",t,flags=re.S)
cls=collections.Counter(re.findall(r'class="([^"]+)"',t))
print("CLASSES",cls.most_common(80))
i=t.find("Projects-Table"); i = i if i>0 else t.find("<table")
print("CHUNK", re.sub(r"\s+"," ",t[i:i+9000]))
links=re.findall(r'href="(https://icodrops.com/[a-z0-9-]+/)"',t)
print("LINKS",len(links),links[:40])
if links:
    d=get(links[3]); d=re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>","",d,flags=re.S)
    print("DETAILCLASSES",collections.Counter(re.findall(r'class="([^"]+)"',d)).most_common(80))
    j=d.find("<main"); print("DETAIL", re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," | ",d[j:j+40000]))[:9000])
for u in ["https://daomaker.com/","https://www.kucoin.com/spotlight-center"]:
    x=get(u); nd=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',x,re.S).group(1))
    print("NEXT",u,json.dumps(nd["props"]["pageProps"])[:3000])
