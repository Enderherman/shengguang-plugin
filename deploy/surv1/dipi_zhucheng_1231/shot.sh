# name x y z tx ty tz [wait]
while [ $# -ge 7 ]; do echo "execute positioned $2 $3 $4 facing $5 $6 $7 run tp Steve ~ ~ ~ ~ ~" > /tmp/w/srv/in; sleep ${W:-9}; DISPLAY=:9 import -window root /tmp/w/shots/$1.png; shift 7; done
