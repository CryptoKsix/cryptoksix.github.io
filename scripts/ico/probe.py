import urllib.request, re, json, sys, gzip, collections, html
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"text/html,application/json;q=0.9,*/*;q=0.8","Accept-Language":"en-US,en;q=0.9","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return b.decode("utf-8","replace")
strip=lambda t: re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>|<noscript.*?</noscript>","",t,flags=re.S)
txt=lambda s: re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",s))).strip()
t=strip(get("https://icodrops.com/"))
sec=None; sales=[]
for m in re.finditer(r'id="(activeList|upcomingList|endedList)"|<a class="All-Projects__item" href="([^"]+)"(.*?)</a>\s*(?=<a class="All-Projects__item"|</div>\s*</div>|<a class="All-Projects__btn)',t,re.S):
    if m.group(1): sec=m.group(1); continue
    h,c=m.group(2),m.group(3)
    g=lambda rx: (lambda x: txt(x.group(1)) if x else "")(re.search(rx,c,re.S))
    row=[sec,h,g(r'Project-Card__name[^>]*>(.*?)</span>'),g(r'data-go-to-sale="([^"]+)"'),g(r'Platform-Time__time">(.*?)</time>'),g(r'Project-Card__type">(.*?)</div>'),g(r'Tvl-Investors__value">(.*?)</span>'),g(r'Cpsl-Platform-Time__avt">\s*<img[^>]*alt="([^"]+)"')]
    print("ROW"," | ".join(row)); sales.append(row)
for h in ["/gno-land/"]+[r[1] for r in sales if re.search(r"ICO|IDO|IEO|Public|Sale|Launch",r[3])][:2]:
    d=strip(get("https://icodrops.com"+h)); j=d.find("breadcrumbs")
    print("DTXT",h,txt(d[j:])[:5000])
    k=d.find("Project-Page-Rounds"); print("DROUNDS",h,re.sub(r"\s+"," ",d[k:k+7000]))
