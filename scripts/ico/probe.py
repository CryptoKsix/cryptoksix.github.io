import urllib.request, json, sys, gzip
UA={"User-Agent":"Mozilla/5.0 Chrome/131.0","Accept":"application/json","Accept-Encoding":"gzip","Content-Type":"application/json"}
def get(u,data=None):
    r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return b.decode()
tests=[("okx","https://www.okx.com/api/v5/public/instruments?instType=SWAP",None),
("okxfut","https://www.okx.com/api/v5/public/instruments?instType=FUTURES",None),
("bybit","https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000",None),
("bybit2","https://api.bytick.com/v5/market/instruments-info?category=linear&limit=1000",None),
("bnfut","https://fapi.binance.com/fapi/v1/exchangeInfo",None),
("hl","https://api.hyperliquid.xyz/info",json.dumps({"type":"meta"}).encode()),
("aevo","https://api.aevo.xyz/markets?instrument_type=PERPETUAL",None),
("whales","https://api.whales.market/v2/tokens?type=pre_market&take=50",None),
("gate","https://api.gateio.ws/api/v4/futures/usdt/contracts",None),
("kucoinfut","https://api-futures.kucoin.com/api/v1/contracts/active",None),
]
for n,u,d in tests:
    try:
        t=get(u,d); print("OK",n,len(t))
        j=json.loads(t)
        if n.startswith("okx"):
            pm=[x for x in j["data"] if x.get("ruleType")!="normal"]; print("  okx ruleTypes",set(x.get("ruleType") for x in j["data"]),[ (x["instId"],x["state"],x.get("ruleType")) for x in pm][:30])
        elif n.startswith("bybit"):
            l=j["result"]["list"]; print("  keys",list(l[0].keys())); print("  pre",[(x["symbol"],x.get("status")) for x in l if x.get("isPreListing")][:30])
        elif n=="bnfut":
            s=j["symbols"]; print("  subtypes",set(t for x in s for t in x.get("underlyingSubType",[]))); print("  pre",[x["symbol"] for x in s if any("PRE" in t.upper() for t in x.get("underlyingSubType",[]))][:30])
        elif n=="hl":
            u0=j["universe"]; print("  keys",set(k for x in u0 for k in x)); print("  sample",[x for x in u0 if len(x)>3][:10], u0[-15:])
        elif n=="aevo":
            print("  sample",j[:2] if isinstance(j,list) else str(j)[:500]); print("  pre",[x.get("instrument_name") for x in j if x.get("pre_launch") or x.get("is_pre_launch")][:30])
        elif n=="gate":
            print("  keys",list(j[0].keys())); print("  pre",[(x["name"]) for x in j if x.get("is_pre_market") or x.get("in_delisting") is None][:20], [x["name"] for x in j if "pre" in json.dumps(x).lower()][:20])
        elif n=="kucoinfut":
            print("  keys",list(j["data"][0].keys())); print("  pre",[x["symbol"] for x in j["data"] if "pre" in json.dumps(x).lower()][:20])
        else: print("  ",t[:800])
    except Exception as e: print("ERR",n,repr(e)[:200])
