import urllib.request, re, json, sys, gzip, collections
UA={"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"text/html,application/json;q=0.9,*/*;q=0.8","Accept-Language":"en-US,en;q=0.9","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return b.decode("utf-8","replace")
strip=lambda t: re.sub(r"<script.*?</script>|<style.*?</style>|<svg.*?</svg>","",t,flags=re.S)
t=strip(get("https://icodrops.com/"))
for m in re.finditer(r'class="All-Projects__title"[^>]*>(.*?)<',t,re.S): print("SECTION",m.group(1).strip())
i=t.find('class="All-Projects__item"')
print("CARDS", re.sub(r"\s+"," ",t[i-200:i+5000]))
hrefs=re.findall(r'<a[^>]+href="([^"]+)"[^>]*class="[^"]*Project-Card',t)+re.findall(r'class="All-Projects__item"[^>]*>\s*<a[^>]+href="([^"]+)"',t)
print("HREFS",len(hrefs),hrefs[:20])
allh=collections.Counter(re.findall(r'href="([^"#]+)"',t)); print("ALLH",[h for h in allh if 'icodrops' in h or h.startswith('/')][:80])
