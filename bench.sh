set -eu

ab -n 1000 -c 10 http://nginx:8000/sample.html
ab -n 1000 -c 10 -H 'Host: localhost' http://web:8000/sample.html
ab -n 1000 -c 10 -H 'Host: localhost' http://web:8000/bench/
ab -n 1000 -c 10 -H 'Host: localhost' http://nginx:8000/bench/
wget -qO /dev/null --header='Host: localhost' http://nginx:8000/bench/cache/
wget -SO /dev/null --header='Host: localhost' http://nginx:8000/bench/cache/ 2>&1 | grep -i 'X-Cache: HIT'
ab -n 1000 -c 10 -H 'Host: localhost' http://nginx:8000/bench/cache/
