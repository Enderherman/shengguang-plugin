cd /tmp/w/srv; pkill -f net.minecraft.client.main.Main; sleep 1; n=$(grep -c "Steve joined" boot.log)
(DISPLAY=:9 LIBGL_ALWAYS_SOFTWARE=1 SDL_VIDEO_FORCE_EGL=1 SDL_VIDEO_X11_FORCE_EGL=1 bash /tmp/w/scripts/launch.sh "$1" $2 > /tmp/w/cl/log 2>&1 &)
for i in $(seq 60); do [ $(grep -c "Steve joined" boot.log) -gt $n ] && break; grep -q "BackendCreation" /tmp/w/cl/log && [ $i -gt 12 ] && { grep Backend /tmp/w/cl/log; exit; }; sleep 1; done; echo joined after $i; sleep 13
shift 2; while [ $# -gt 0 ]; do echo "zm open $1 Steve" > in; sleep 1.5; DISPLAY=:9 xdotool mousemove $3 $4; sleep .7; DISPLAY=:9 import -window root $2; shift 4; done
grep -iE "caidan|missing|sg:" /tmp/w/cl/log | head
