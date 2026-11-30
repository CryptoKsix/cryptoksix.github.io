import urllib.request, re, json, sys, gzip, collections, html
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"text/html,application/json;q=0.9,*/*;q=0.8","Accept-Language":"en-US,en;q=0.9","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return b.decode("utf-8","replace")
strip=lambda t: re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>","",t,flags=re.S)
txt=lambda s: re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",s))).strip()
sales=[]
for cat in ["active-ico","upcoming-ico"]:
    t=strip(get("https://icodrops.com/category/%s/"%cat))
    cards=re.findall(r'class="All-Projects__item" href="([^"]+)"(.*?)</a>\s*(?=<a class="All-Projects__item"|</div>)',t,re.S)
    if not cards: cards=[(m.group(1),t[m.end():m.end()+3000]) for m in re.finditer(r'href="(/[a-z0-9-]+/)"[^>]*x-data="projectCardLinkControl',t)]
    print("CAT",cat,len(cards))
    for h,c in cards:
        nm=txt(re.search(r'Project-Card__name[^>]*>(.*?)</span>',c,re.S).group(1)) if 'Project-Card__name' in c else ''
        ty=re.search(r'data-go-to-sale="([^"]+)"',c); tm=re.search(r'Platform-Time__time">(.*?)</time>',c,re.S)
        cat2=re.search(r'Project-Card__type">(.*?)</div>',c,re.S)
        print("  ",h,"|",nm,"|",ty and ty.group(1),"|",tm and txt(tm.group(1)),"|",cat2 and txt(cat2.group(1)))
        if ty and re.search(r"ICO|IDO|IEO|Sale|Launch",ty.group(1)): sales.append(h)
for h in sales[:2]:
    d=strip(get("https://icodrops.com"+h))
    print("DCLS",collections.Counter(re.findall(r'class="([^"]+)"',d)).most_common(120))
    j=d.find("<main"); print("DTXT",h,txt(d[j:])[:7000])
    k=d.find("Sale"); print("DRAW",re.sub(r"\s+"," ",d[j:j+15000]))
