cd /tmp/w/cl; mkdir -p run/resourcepacks; cp ../pack.zip run/resourcepacks/
printf 'version:5000\nlang:zh_cn\nguiScale:%s\nresourcePacks:%s\nmaxFps:20\nrenderDistance:2\nsoundCategory_master:0.0\nonboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nskipMultiplayerWarning:true\njoinedFirstServer:true\n' "${2:-3}" "$1" > run/options.txt
CP=$(find /tmp/w/cl/lib -name "*.jar" | tr "\n" ":")/tmp/w/cl/client.jar
cd run; exec ../jre/bin/java -Xmx2G -cp "$CP" net.minecraft.client.main.Main --username Steve --version 26.3 --gameDir . --assetsDir ../assets --assetIndex $(python3 -c "import json;print(json.load(open('/tmp/w/cl/v.json'))['assetIndex']['id'])") --uuid 5627dd98e6be3c21b8a8e92344183641 --accessToken 0 --width 1280 --height 960 --quickPlayMultiplayer 127.0.0.1:25570
