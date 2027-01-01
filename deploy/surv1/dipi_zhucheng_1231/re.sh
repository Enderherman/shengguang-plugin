cd /tmp/w; python3 gen/zc.py && python3 gen/pack.py && echo reload > srv/in && sleep 3 && echo 'function zc:b' > srv/in && sleep 4
