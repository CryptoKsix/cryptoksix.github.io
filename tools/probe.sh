#!/usr/bin/env bash
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
mkdir -p probe
i=0
while read -r url; do
  [ -z "$url" ] && continue
  i=$((i+1))
  code=$(curl -sS -L -m 25 -A "$UA" -H "Accept-Language: en-US,en;q=0.9" -o "probe/$i.out" -w "%{http_code} %{size_download} %{url_effective}" "$url" 2>&1)
  echo "##### [$i] $url"
  echo "-> $code"
  head -c 1500 "probe/$i.out" | tr '\n' ' '; echo; echo
done <<'URLS'
https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=93&pageNo=1&pageSize=5
https://www.binance.com/bapi/composite/v1/public/cms/article/catalog/list/query?catalogId=93&pageNo=1&pageSize=5
https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&pageNo=1&pageSize=5
https://www.binance.info/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=93&pageNo=1&pageSize=5
https://www.okx.com/api/v5/support/announcement-types
https://www.okx.com/api/v5/support/announcements?annType=announcements-latest-events
https://api.bybit.com/v5/announcements/index?locale=en-US&type=latest_activities&limit=5
https://api.bytick.com/v5/announcements/index?locale=en-US&type=latest_activities&limit=5
https://api.bitget.com/api/v2/public/annoucements?annType=trading_competitions_promotions&language=en_US
https://api.bitget.com/api/v2/public/annoucements?annType=latest_news&language=en_US
https://api.kucoin.com/api/v3/announcements?annType=activities&lang=en_US&pageSize=5
https://open-api.bingx.com/openApi/content/v1/announcement?contentType=LatestPromotions&language=en-us&page=1
https://www.gate.com/announcements/activity
https://www.gate.com/announcements
https://www.gate.io/rss/announcement
https://www.gate.com/apiw/v2/announcement/list?page=1&limit=5&lang=en
https://www.gate.com/campaigns
https://whitebit.com/news
https://blog.whitebit.com/en/feed/
https://whitebit.com/api/v4/public/news
https://whitebit.com/promotions
https://www.mexc.com/api/operation/announcements?lang=en-US
URLS
