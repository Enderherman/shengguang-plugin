@echo off
chcp 65001 >nul
cd /d %~dp0
"D:\environment\JAVA\jdk-25\bin\java.exe" -Dstdout.encoding=UTF-8 --enable-native-access=ALL-UNNAMED -Xmx64M -XX:+UseSerialGC -jar SG-Guaji-1.0.0.jar
pause
