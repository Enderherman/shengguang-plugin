package pw.mc1800.sg.guaji;

import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.TextComponent;
import net.kyori.adventure.text.TranslatableComponent;
import org.cloudburstmc.math.vector.Vector3d;
import org.geysermc.mcprotocollib.network.ClientSession;
import org.geysermc.mcprotocollib.network.Session;
import org.geysermc.mcprotocollib.network.event.session.DisconnectedEvent;
import org.geysermc.mcprotocollib.network.event.session.SessionAdapter;
import org.geysermc.mcprotocollib.network.factory.ClientNetworkSessionFactory;
import org.geysermc.mcprotocollib.network.packet.Packet;
import org.geysermc.mcprotocollib.protocol.MinecraftProtocol;
import org.geysermc.mcprotocollib.protocol.data.ProtocolState;
import org.geysermc.mcprotocollib.protocol.data.game.ClientCommand;
import org.geysermc.mcprotocollib.protocol.data.game.entity.player.HandPreference;
import org.geysermc.mcprotocollib.protocol.data.game.entity.player.PositionElement;
import org.geysermc.mcprotocollib.protocol.data.game.setting.ChatVisibility;
import org.geysermc.mcprotocollib.protocol.data.game.setting.ParticleStatus;
import org.geysermc.mcprotocollib.protocol.data.game.setting.SkinPart;
import org.geysermc.mcprotocollib.protocol.packet.common.clientbound.ClientboundPingPacket;
import org.geysermc.mcprotocollib.protocol.packet.common.serverbound.ServerboundClientInformationPacket;
import org.geysermc.mcprotocollib.protocol.packet.common.serverbound.ServerboundPongPacket;
import org.geysermc.mcprotocollib.protocol.packet.configuration.clientbound.ClientboundSelectKnownPacks;
import org.geysermc.mcprotocollib.protocol.packet.ingame.clientbound.ClientboundLoginPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.clientbound.ClientboundSystemChatPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.clientbound.entity.player.ClientboundPlayerPositionPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.clientbound.entity.player.ClientboundSetHealthPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.clientbound.level.ClientboundChunkBatchFinishedPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.serverbound.ServerboundChatCommandPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.serverbound.ServerboundClientCommandPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.serverbound.ServerboundClientTickEndPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.serverbound.ServerboundPlayerLoadedPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.serverbound.player.ServerboundMovePlayerPosPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.clientbound.ClientboundStartConfigurationPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.serverbound.level.ServerboundAcceptTeleportationPacket;
import org.geysermc.mcprotocollib.protocol.packet.ingame.serverbound.level.ServerboundChunkBatchReceivedPacket;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/** 让几个账号登录后挂在指定的区。所有动作都在同一个线程里排队做。 */
public final class Main {
    static final ScheduledExecutorService LOOP = Executors.newSingleThreadScheduledExecutor();
    static final Map<String, Bot> BOTS = new LinkedHashMap<>();
    static String host, target;
    static int port, retry;
    static List<String> afterJoin;

    static void log(String s) {
        System.out.println(LocalDateTime.now().format(DateTimeFormatter.ofPattern("MM-dd HH:mm:ss")) + " " + s);
    }

    public static void main(String[] args) throws Exception {
        Path dir = Path.of(args.length > 0 ? args[0] : ".");
        Properties c = new Properties();
        try (Reader r = Files.newBufferedReader(dir.resolve("guaji.properties"))) {
            c.load(r);
        }
        host = c.getProperty("host", "127.0.0.1");
        port = Integer.parseInt(c.getProperty("port", "25565").trim());
        target = c.getProperty("server", "surv1").trim();
        retry = Integer.parseInt(c.getProperty("retry-seconds", "60").trim());
        afterJoin = List.of(c.getProperty("after-join", "").split(";")).stream().map(String::trim).filter(s -> !s.isEmpty()).toList();
        for (String line : Files.readAllLines(dir.resolve("accounts.txt"))) {
            line = line.replace("\uFEFF", "").trim();
            String[] a = line.split("\\s+", 2);
            if (line.startsWith("#") || a.length < 2) continue;
            if (a[1].contains("密码")) {
                log(a[0] + " 还没填密码，先跳过（在 accounts.txt 里填）");
                continue;
            }
            BOTS.put(a[0].toLowerCase(), new Bot(a[0], a[1]));
        }
        log("共 " + BOTS.size() + " 个账号。可以输入：list / off 名字 / on 名字 / stop");
        int delay = 0;
        for (Bot b : BOTS.values()) {
            LOOP.schedule(b::connect, delay, TimeUnit.SECONDS);   // 错开，代理对同一 IP 有登录间隔限制
            delay += 6;
        }
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        for (String l; (l = in.readLine()) != null; ) {
            String[] a = l.trim().split("\\s+");
            LOOP.execute(() -> command(a));
        }
        Thread.currentThread().join();   // 没有控制台输入时也一直挂着
    }

    static void command(String[] a) {
        Bot b = a.length > 1 ? BOTS.get(a[1].toLowerCase()) : null;
        switch (a[0].toLowerCase()) {
            case "stop", "end", "exit" -> {
                BOTS.values().forEach(Bot::off);
                log("已全部下线");
                LOOP.schedule(() -> System.exit(0), 1, TimeUnit.SECONDS);
            }
            case "list" -> BOTS.values().forEach(x -> log(x.name + "：" + x.state));
            case "off", "on" -> {
                if (b == null) log("没有这个账号");
                else if (a[0].equalsIgnoreCase("off")) b.off();
                else b.on();
            }
            case "" -> { }
            default -> log("可以输入：list / off 名字 / on 名字 / stop");
        }
    }

    static String plain(Component c) {
        StringBuilder sb = new StringBuilder();
        if (c instanceof TextComponent t) sb.append(t.content());
        if (c instanceof TranslatableComponent t) {
            sb.append(t.key());
            t.arguments().forEach(x -> sb.append(' ').append(plain(x.asComponent())));
        }
        c.children().forEach(x -> sb.append(plain(x)));
        return sb.toString();
    }

    static final class Bot extends SessionAdapter {
        final String name, password;
        final int index = BOTS.size();
        String state = "没上线";
        boolean wanted = true;
        int fails;          // 连着几次没走到目标区就断了
        int stay;           // 每换一次服加一
        long lobbySeed;     // 用世界种子认出是不是大厅
        int joins;          // 这次连接进过几个服：1 = 大厅
        int epoch;          // 每次连接加一，旧连接留下的定时动作作废
        ClientSession session;
        double x, y, z;
        float yaw, pitch;
        volatile boolean placed;   // 服务器告诉过站在哪了
        boolean kicked;            // 上次在区里被踢，下次先回出生点（多半是停在了半空）

        Bot(String name, String password) {
            this.name = name;
            this.password = password;
        }

        void connect() {
            if (!wanted || session != null) return;
            epoch++;
            joins = 0;
            state = "正在连接";
            session = ClientNetworkSessionFactory.factory().setAddress(host, port)
                    .setProtocol(new MinecraftProtocol(name)).create();
            session.addListener(this);
            session.connect(false);
        }

        void later(int seconds, Runnable r) {
            int e = epoch;
            LOOP.schedule(() -> {
                if (e == epoch && session != null) {
                    try {
                        r.run();
                    } catch (Exception ex) {
                        log(name + " 出错：" + ex);
                    }
                }
            }, seconds, TimeUnit.SECONDS);
        }

        void cmd(String c) {
            // 换区的一瞬间不在游戏状态，发了会断线
            if (session.getPacketProtocol() instanceof MinecraftProtocol p && p.getOutboundState() == ProtocolState.GAME) {
                session.send(new ServerboundChatCommandPacket(c));
            }
        }

        void on() {
            wanted = true;
            fails = 0;
            connect();
        }

        void off() {
            wanted = false;
            state = "已下线（手动）";
            if (session != null) session.disconnect(Component.text("手动下线"));
        }

        void info(Session s) {
            s.send(new ServerboundClientInformationPacket("zh_cn", 2, ChatVisibility.FULL, true,
                    List.of(SkinPart.values()), HandPreference.RIGHT_HAND, false, true, ParticleStatus.MINIMAL));
        }

        @Override
        public void packetReceived(Session s, Packet p) {
            if (p instanceof ClientboundSelectKnownPacks) {
                info(s);
            } else if (p instanceof ClientboundPingPacket q) {
                s.send(new ServerboundPongPacket(q.getId()));
            } else if (p instanceof ClientboundChunkBatchFinishedPacket) {
                s.send(new ServerboundChunkBatchReceivedPacket(4));
            } else if (p instanceof ClientboundPlayerPositionPacket q) {
                Vector3d v = q.getPosition();
                List<PositionElement> r = q.getRelatives();
                x = v.getX() + (r.contains(PositionElement.X) ? x : 0);
                y = v.getY() + (r.contains(PositionElement.Y) ? y : 0);
                z = v.getZ() + (r.contains(PositionElement.Z) ? z : 0);
                yaw = q.getYRot() + (r.contains(PositionElement.Y_ROT) ? yaw : 0);
                pitch = q.getXRot() + (r.contains(PositionElement.X_ROT) ? pitch : 0);
                s.send(new ServerboundAcceptTeleportationPacket(q.getId(), x, y, z, yaw, pitch));
                placed = true;
            } else if (p instanceof ClientboundSetHealthPacket q && q.getHealth() <= 0) {
                LOOP.execute(() -> later(2, () -> session.send(new ServerboundClientCommandPacket(ClientCommand.PERFORM_RESPAWN))));
            } else if (p instanceof ClientboundLoginPacket q) {
                placed = false;
                long seed = q.getCommonPlayerSpawnInfo().getHashedSeed();
                info(s);
                s.send(ServerboundPlayerLoadedPacket.INSTANCE);
                LOOP.execute(() -> joined(seed));
            } else if (p instanceof ClientboundStartConfigurationPacket) {
                placed = false;
            } else if (p instanceof ClientboundSystemChatPacket q && !q.isOverlay()) {
                String t = plain(q.getContent());
                if (t.contains("multiplayer.disconnect.flying")) {
                    kicked = true;
                }
                if (System.getenv("GUAJI_DEBUG") != null) log(name + " 收到：" + t);
            }
        }

        void joined(long seed) {
            joins++;
            stay++;
            if (joins == 1) {
                lobbySeed = seed;
                later(1, this::stand);
                state = "在大厅，正在登录";
                later(3, () -> cmd("login " + password));
                later(7, this::go);
                return;
            }
            if (seed == lobbySeed) {   // 区服重启或把人踢了，代理会退回大厅；go() 会再过去
                state = "被退回大厅，等着回去";
                log(name + " 被退回大厅，每分钟试一次回去");
                return;
            }
            fails = 0;
            state = "已在 " + target;
            log(name + " 已进入 " + target);
            int here = stay;
            int d = 5;
            if (kicked) {
                later(2, () -> cmd("spawn"));
                kicked = false;
                d = 10;
            }
            for (String c : afterJoin) {
                later(d, () -> {
                    if (here == stay) cmd(c);   // 中途换了服就不发，大厅发快了会被踢
                });
                d += 6;
            }
        }

        /** 和正常客户端一样每秒报一次原地站着，不然会被当成飞行踢掉。位置没变，不算动过，不影响挂机状态。 */
        void stand() {
            if (placed && session.getPacketProtocol() instanceof MinecraftProtocol p && p.getOutboundState() == ProtocolState.GAME) {
                session.send(new ServerboundMovePlayerPosPacket(true, false, x, y, z));
                session.send(ServerboundClientTickEndPacket.INSTANCE);   // 26.3 起一次位置要配一次「这一刻结束」，不配会被踢
            }
            later(1, this::stand);
        }

        /** 每 60 秒说一次要去目标区：已经在那边时代理只回一句「已经在了」，被退回大厅时会自动回去。 */
        void go() {
            cmd("server " + target);
            later(60, this::go);
        }

        @Override
        public void disconnected(DisconnectedEvent e) {
            String why = plain(e.getReason());
            if (why.contains("multiplayer.disconnect.flying")) kicked = true;
            LOOP.execute(() -> {
                if (e.getSession() != session) return;
                session = null;
                epoch++;
                if (!wanted) {
                    log(name + " 已下线");
                    return;
                }
                boolean inLobby = joins == 1;
                int wait = retry + index * 6;   // 错开，几个号同时重连会被代理当成登录太快
                if (inLobby && ++fails >= 3) {   // 多半是密码不对，别一直试
                    wanted = false;
                    state = "登录失败 3 次，停了";
                    log(name + " 登录失败 3 次，不再重连。原因：" + why + "。改好后输入 on " + name);
                    return;
                }
                state = "断线，等重连";
                log(name + " 断线：" + why + "；" + wait + " 秒后重连");
                LOOP.schedule(this::connect, wait, TimeUnit.SECONDS);
            });
        }
    }
}
