set -x
curl -s -i -m 20 -H "Origin: https://cryptoksix.github.io" https://abacus.jasoncameron.dev/get/cryptoksix-probe/t1 | head -25
curl -s -i -m 20 -H "Origin: https://cryptoksix.github.io" https://abacus.jasoncameron.dev/hit/cryptoksix-probe/t1 | head -25
curl -s -i -m 20 -H "Origin: https://cryptoksix.github.io" https://api.counterapi.dev/v1/cryptoksix-probe/t1/up | head -25
curl -s -i -m 20 -H "Origin: https://cryptoksix.github.io" https://api.counterapi.dev/v1/cryptoksix-probe/t1/ | head -25
true
