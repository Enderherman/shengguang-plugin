package pw.mc1800.sg.hub;

import com.google.gson.JsonParser;
import org.bukkit.Bukkit;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.scheduler.BukkitTask;

import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * 定时对各区发服务器列表 ping：连得上就用它报的人数（含 FakePresence 的假人），连不上就当没运行。
 * 已经在运行的区要连续 3 次没回应才算关，免得偶尔卡一下就显示没开放。
 */
final class ZonePing {

    private static final int CLOSE_AFTER = 3;

    private final HubPlugin plugin;
    /** 人数；-1 = 没运行；没有这个键 = 还没查到。 */
    private final Map<String, Integer> online = new ConcurrentHashMap<>();
    private final Map<String, Integer> fails = new ConcurrentHashMap<>();
    private volatile Map<String, InetSocketAddress> zones = Map.of();
    private volatile String openLine = "";
    private volatile String closedLine = "";
    private BukkitTask task;

    ZonePing(HubPlugin plugin) {
        this.plugin = plugin;
    }

    void load(ConfigurationSection oc) {
        stop();
        Map<String, InetSocketAddress> m = new LinkedHashMap<>();
        ConfigurationSection c = oc == null ? null : oc.getConfigurationSection("ping");
        if (c != null) {
            for (String name : c.getKeys(false)) {
                String[] p = c.getString(name, "").split(":");
                try {
                    m.put(name, new InetSocketAddress(p[0], Integer.parseInt(p[1])));
                } catch (RuntimeException e) {
                    plugin.getLogger().warning("online-count.ping." + name + " 要写成 地址:端口");
                }
            }
        }
        zones = m;
        online.keySet().retainAll(m.keySet());
        fails.keySet().retainAll(m.keySet());
        if (m.isEmpty()) {
            return;
        }
        openLine = oc.getString("door-open", "&6在线人数&b: &a{online}&b/&c100");
        closedLine = oc.getString("door-closed", "&e版本更新暂未开放");
        long ticks = Math.max(2, oc.getInt("interval-seconds", 5)) * 20L;
        AtomicBoolean busy = new AtomicBoolean();
        task = Bukkit.getScheduler().runTaskTimerAsynchronously(plugin, () -> {
            if (busy.compareAndSet(false, true)) {
                try {
                    m.forEach(this::check);
                } finally {
                    busy.set(false);
                }
            }
        }, 20L, ticks);
    }

    void stop() {
        if (task != null) {
            task.cancel();
            task = null;
        }
    }

    boolean has(String zone) {
        return zones.containsKey(zone);
    }

    boolean active() {
        return !zones.isEmpty();
    }

    int online(String zone) {
        return Math.max(0, online.getOrDefault(zone, 0));
    }

    /** 本服真人 + 各区报的人数。 */
    int total() {
        int sum = Bukkit.getOnlinePlayers().size();
        for (String z : zones.keySet()) {
            sum += online(z);
        }
        return sum;
    }

    /** 门口那一行字。 */
    String doorLine(String zone) {
        return online.getOrDefault(zone, 0) < 0 ? closedLine : openLine.replace("{online}", String.valueOf(online(zone)));
    }

    private void check(String zone, InetSocketAddress addr) {
        Integer old = online.get(zone);
        int now;
        try {
            now = ping(addr);
            fails.remove(zone);
        } catch (IOException | RuntimeException e) {
            if (old != null && old >= 0 && fails.merge(zone, 1, Integer::sum) < CLOSE_AFTER) {
                return;
            }
            now = -1;
        }
        online.put(zone, now);
        if (now < 0 != (old != null && old < 0)) {
            plugin.getLogger().info(zone + (now < 0 ? " 没在运行，门口显示暂未开放" : " 已在运行，门口显示人数"));
        }
    }

    private static int ping(InetSocketAddress addr) throws IOException {
        try (Socket s = new Socket()) {
            s.setSoTimeout(3000);
            s.connect(addr, 2000);
            byte[] host = addr.getHostString().getBytes(StandardCharsets.UTF_8);
            ByteArrayOutputStream hs = new ByteArrayOutputStream();
            DataOutputStream d = new DataOutputStream(hs);
            d.writeByte(0);
            writeVarInt(d, 0);
            writeVarInt(d, host.length);
            d.write(host);
            d.writeShort(addr.getPort());
            writeVarInt(d, 1);
            ByteArrayOutputStream all = new ByteArrayOutputStream();
            DataOutputStream out = new DataOutputStream(all);
            writeVarInt(out, hs.size());
            hs.writeTo(out);
            out.write(new byte[]{1, 0});
            s.getOutputStream().write(all.toByteArray());

            DataInputStream in = new DataInputStream(s.getInputStream());
            readVarInt(in);
            if (readVarInt(in) != 0) {
                throw new IOException("不是状态回应");
            }
            int len = readVarInt(in);
            if (len < 0 || len > 1 << 20) {
                throw new IOException("状态回应长度不对");
            }
            String json = new String(in.readNBytes(len), StandardCharsets.UTF_8);
            var players = JsonParser.parseString(json).getAsJsonObject().getAsJsonObject("players");
            return players == null ? 0 : Math.max(0, players.get("online").getAsInt());
        }
    }

    private static void writeVarInt(DataOutputStream out, int v) throws IOException {
        while ((v & ~127) != 0) {
            out.writeByte(v & 127 | 128);
            v >>>= 7;
        }
        out.writeByte(v);
    }

    private static int readVarInt(DataInputStream in) throws IOException {
        int v = 0;
        for (int shift = 0; shift < 35; shift += 7) {
            byte b = in.readByte();
            v |= (b & 127) << shift;
            if (b >= 0) {
                return v;
            }
        }
        throw new IOException("VarInt 太长");
    }
}
