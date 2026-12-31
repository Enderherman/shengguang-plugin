# 生存一区主菜单外观（设计中，没有部署）

- icons.py 小图，menu.py 底图和按钮，make.py 合进现有材质包（用法见文件开头）。
- caidan_yulan.py：测试用，从 12-29 的 caidan.yml 推出现在的排布，生成旧版、新版两份 zMenu 菜单。真要上线，得从线上当时的 caidan.yml 改。
- client.py 下载客户端，launch.sh、shot.sh 在云端开真客户端截图（要 Xvfb、mesa、xdotool；必须 SDL_VIDEO_FORCE_EGL=1，不然起不来）。
- font/：Fusion Pixel（缝合像素字体，OFL 许可）10px、12px，只用来画图，不进材质包。
