import urllib.request, re, json, sys, gzip, collections, html
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"text/html,application/json;q=0.9,*/*;q=0.8","Accept-Language":"en-US,en;q=0.9","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return b.decode("utf-8","replace")
txt=lambda s: re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",s))).strip()
raw=get("https://icodrops.com/")
print("APIS",sorted(set(re.findall(r'["\'](/(?:api|ajax)[^"\']{0,80})["\']',raw)))[:40])
print("FETCHES",sorted(set(re.findall(r'fetch\(\s*[`"\']([^`"\']+)',raw)))[:40])
cat=get("https://icodrops.com/category/active-ico/")
print("CATLEN",len(cat),"cards",cat.count("Project-Card"),"rows",collections.Counter(re.findall(r'class="([A-Z][\w-]*(?:Row|Table|Item|Line)[\w-]*)"',cat)).most_common(20))
i=cat.find('Project'); j=cat.find('<main'); print("CATMAIN",re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<svg.*?</svg>","",cat[j:],flags=re.S))[:6000])
d=get("https://icodrops.com/gno-land/"); d2=re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>","",d,flags=re.S)
j=d2.find("<main"); print("DTXT",txt(d2[j:])[:6000])
print("DCLS",collections.Counter(re.findall(r'class="([^"]+)"',d2)).most_common(100))
