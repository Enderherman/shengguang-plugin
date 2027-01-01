package pw.mc1800.sg.network;

import io.netty.channel.Channel;
import java.util.*;
import java.util.concurrent.atomic.AtomicIntegerArray;
import org.bukkit.Bukkit;
import org.bukkit.command.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.plugin.java.JavaPlugin;
import io.papermc.paper.event.packet.PlayerChunkLoadEvent;

/** 生存区独立网络监控，所有玩家状态和视距修改都只在主线程处理。 */
public final class NetworkPlugin extends JavaPlugin implements Listener {
    private final Map<UUID, Session> sessions = new HashMap<>();
    private ViewPolicy.Rules rules;
    private String mode;
    private boolean bytes, adaptive, warned;
    private AtomicIntegerArray counts;
    private long until, sampleNanos;
    private int packetSeconds, horizon;
    private double budget;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        if (!getConfig().getBoolean("enabled", true)) {
            Bukkit.getPluginManager().disablePlugin(this);
            return;
        }
        bytes = getConfig().getBoolean("bytes", true);
        packetSeconds = Math.clamp(getConfig().getInt("packet-seconds", 30), 1, 300);
        mode = getConfig().getString("view.mode", "off");
        if (!Set.of("off", "shadow", "apply").contains(mode)) mode = "off";
        horizon = Math.clamp(getConfig().getInt("view.lookahead-ms", 600), 0, 3000);
        budget = Math.max(0, getConfig().getDouble("view.backend-budget-mbps"));
        adaptive = getConfig().getBoolean("view.adaptive");
        rules = new ViewPolicy.Rules(Math.clamp(setting("minimum", 4), 2, 32), setting("max-drop", 2),
                setting("grace-seconds", 15), setting("pressure-seconds", 10), setting("cooldown-seconds", 30),
                setting("recovery-seconds", 60), setting("blocks-per-second", 12), setting("chunks-per-second", 20),
                setting("extra-ping-ms", 80), setting("max-mspt", 45));
        Bukkit.getPluginManager().registerEvents(this, this);
        Bukkit.getOnlinePlayers().forEach(this::track);
        Bukkit.getScheduler().runTaskTimer(this, this::sample, 20, 20);
    }

    private int setting(String key, int fallback) {
        return Math.max(1, getConfig().getInt("view." + key, fallback));
    }

    @Override
    public void onDisable() {
        sessions.forEach((id, s) -> s.close(Bukkit.getPlayer(id)));
        sessions.clear();
    }

    @EventHandler
    public void join(PlayerJoinEvent e) {
        track(e.getPlayer());
    }

    @EventHandler
    public void quit(PlayerQuitEvent e) {
        Session s = sessions.remove(e.getPlayer().getUniqueId());
        if (s != null) s.close(e.getPlayer());
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void teleport(PlayerTeleportEvent e) {
        Session s = sessions.get(e.getPlayer().getUniqueId());
        if (s != null) {
            s.skipMovement = true;
            s.policy.resetMotion();
        }
    }

    @EventHandler
    public void world(PlayerChangedWorldEvent e) {
        Player p = e.getPlayer();
        Session s = sessions.get(p.getUniqueId());
        if (s != null) s.reset(p);
    }

    @EventHandler
    public void chunk(PlayerChunkLoadEvent e) {
        Session s = sessions.get(e.getPlayer().getUniqueId());
        if (s != null) s.chunks++;
    }

    private void track(Player p) {
        var s = new Session();
        sessions.put(p.getUniqueId(), s);
        s.reset(p);
        if (!bytes) return;
        try {
            // 沿用 SG-Yinliang 的连接查找方式，每次登录只查一次。
            Object handle = p.getClass().getMethod("getHandle").invoke(p);
            Object listener = handle.getClass().getField("connection").get(handle);
            Object connection = listener.getClass().getField("connection").get(listener);
            Channel c = (Channel) connection.getClass().getField("channel").get(connection);
            s.traffic = new Traffic(c);
            s.traffic.start();
            if (until != 0) s.traffic.classify(counts);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
            warn("连接接入失败：" + ex);
        }
    }

    private void warn(String reason) {
        if (!warned) {
            warned = true;
            getLogger().warning(reason + "。部分监控可能不完整，同类问题不再重复提示。");
        }
    }

    private void sample() {
        long now = System.nanoTime();
        if (until != 0 && now - until >= 0) stop();
        double mspt = Bukkit.getAverageTickTime();
        for (Player p : Bukkit.getOnlinePlayers()) {
            Session s = sessions.get(p.getUniqueId());
            if (s != null) s.sample(p, now);
        }
        double total = 0;
        int connected = 0;
        for (Session s : sessions.values()) {
            if (s.traffic == null || !s.traffic.attached) continue;
            total += s.tx;
            connected++;
        }
        for (Player p : Bukkit.getOnlinePlayers()) {
            Session s = sessions.get(p.getUniqueId());
            if (s == null) continue;
            boolean shared = connected == sessions.size() && ViewPolicy.overShare(budget, total, connected, s.tx);
            s.decide(p, now, mspt, shared);
        }
        sampleNanos = System.nanoTime() - now;
    }

    private void stop() {
        until = 0;
        for (Session s : sessions.values()) if (s.traffic != null) s.traffic.classify(null);
    }

    /** 每次登录持有一份；切世界时清除上个世界的计数、基线和个人上限。 */
    private final class Session {
        Traffic traffic;
        Rates history;
        ViewPolicy policy;
        int chunks, target, applied, normal, client, cap;
        long previous, out, in;
        double x, z, tx, rx, rate, speed;
        boolean skipMovement, yielded;

        void reset(Player p) {
            release(p);
            previous = System.nanoTime();
            history = new Rates();
            policy = new ViewPolicy(previous / 1_000_000_000L);
            chunks = target = normal = 0;
            tx = rx = rate = speed = 0;
            out = traffic == null ? 0 : traffic.sent;
            in = traffic == null ? 0 : traffic.received;
            skipMovement = true;
            cap = getConfig().getInt("view.worlds." + p.getWorld().getName());
            if (cap < 2 || cap > 32 || mode.equals("off")) cap = 0;
        }

        void sample(Player p, long now) {
            double elapsed = Math.max(0.001, (now - previous) / 1e9);
            previous = now;
            var loc = p.getLocation();
            speed = skipMovement ? 0 : Math.hypot(loc.getX() - x, loc.getZ() - z) / elapsed;
            skipMovement = false;
            x = loc.getX();
            z = loc.getZ();
            rate = chunks / elapsed;
            chunks = 0;
            if (traffic != null) {
                long sent = traffic.sent, received = traffic.received;
                tx = (sent - out) * 8e-6 / elapsed;
                rx = (received - in) * 8e-6 / elapsed;
                history.add(tx, elapsed);
                out = sent;
                in = received;
                if (traffic.failed) warn("网络监听器挂载或移除失败");
            }
        }

        void decide(Player p, long now, double mspt, boolean shared) {
            int current = p.getSendViewDistance();
            if (cap == 0) {
                target = current;
                return;
            }
            if (applied != 0 && current != applied) {
                // 实际值与写入值不符，可能有其他插件接管。此连接不再写入。
                applied = 0;
                yielded = true;
            }
            int requested = p.getClientViewDistance();
            if (applied != 0 && requested != client) {
                release(p);
                policy = new ViewPolicy(now / 1_000_000_000L);
                target = 0;
                return;
            }
            client = requested;
            if (applied == 0) normal = current;
            int ceiling = Math.min(normal, requested + 1);
            target = policy.target(rules, now / 1_000_000_000L, ceiling, cap,
                    adaptive, speed, rate, p.getPing(), mspt, shared, horizon);
            if (yielded || !mode.equals("apply") || target < 2) return;
            if (target >= ceiling) release(p);
            else if (target != current) {
                p.setSendViewDistance(target);
                applied = target;
            }
        }

        void release(Player p) {
            if (applied != 0 && p != null && p.getSendViewDistance() == applied) p.setSendViewDistance(-1);
            applied = 0;
        }

        void close(Player p) {
            if (traffic != null) traffic.close();
            release(p);
        }
    }

    @Override
    public boolean onCommand(CommandSender sender, Command cmd, String label, String[] args) {
        String sub = args.length == 0 ? "" : args[0].toLowerCase(Locale.ROOT);
        switch (sub) {
            case "", "world", "diagnose" -> {
                if (args.length > 1) return false;
                overview(sender, sub);
            }
            case "player" -> {
                if (args.length != 2) return false;
                Player p = Bukkit.getPlayerExact(args[1]);
                Session s = p == null ? null : sessions.get(p.getUniqueId());
                if (s == null) sender.sendMessage("玩家不在线或尚未采样");
                else {
                    sender.sendMessage(p.getName() + " · " + p.getWorld().getName() + " · " + p.getPing() + " ms");
                    sender.sendMessage(format("水平速度 %.1f 格/秒，区块 %.1f 个/秒", s.speed, s.rate));
                    sender.sendMessage(s.traffic != null && s.traffic.attached
                            ? format("后端发送 %.3f Mbps，接收 %.3f Mbps", s.tx, s.rx) : "未接入字节统计");
                    if (s.traffic != null && s.traffic.attached) {
                        sender.sendMessage(format("本世界最近 60 次采样发送平均 %.3f，峰值 %.3f Mbps",
                                s.history.average(), s.history.peak()));
                    }
                    sender.sendMessage("客户端视距 " + p.getClientViewDistance() + "，实际发送 " + p.getSendViewDistance()
                            + "，建议 " + (s.target > 0 ? s.target : "待采样") + (s.yielded ? "，已让出控制" : ""));
                    sender.sendMessage("策略：" + (s.cap == 0 ? "未管理" : s.policy.reason()));
                }
            }
            case "packets" -> {
                if (!bytes) {
                    sender.sendMessage("字节监控已关闭，无法分类");
                    return true;
                }
                if (args.length == 2 && args[1].equalsIgnoreCase("start")) {
                    if (until != 0) stop();
                    counts = new AtomicIntegerArray(Traffic.LABELS.length);
                    until = System.nanoTime() + packetSeconds * 1_000_000_000L;
                    for (Session s : sessions.values()) if (s.traffic != null) s.traffic.classify(counts);
                    sender.sendMessage("已开始出站分类，" + packetSeconds + " 秒后自动停止");
                } else if (args.length == 2 && args[1].equalsIgnoreCase("stop")) stop();
                else if (args.length != 1) return false;
                if (counts == null) sender.sendMessage("用 /sgnet packets start 开始统计");
                else {
                    sender.sendMessage((until == 0 ? "已结束" : "统计中") + " · 全服出站包数量，非字节数");
                    for (int i = 0; i < counts.length(); i++) sender.sendMessage(Traffic.LABELS[i] + " " + counts.get(i));
                }
            }
            default -> { return false; }
        }
        return true;
    }

    private void overview(CommandSender sender, String sub) {
        Map<String, Totals> groups = new TreeMap<>();
        for (Player p : Bukkit.getOnlinePlayers()) {
            Session s = sessions.get(p.getUniqueId());
            if (s == null) continue;
            String key = sub.equals("world") ? p.getWorld().getName() : "本服";
            groups.computeIfAbsent(key, k -> new Totals()).add(s);
        }
        sender.sendMessage(format("SG-Network · TPS %.1f · MSPT %.2f · 视距 %s",
                Bukkit.getTPS()[0], Bukkit.getAverageTickTime(), switch (mode) {
                    case "apply" -> "执行";
                    case "shadow" -> "仅建议";
                    default -> "关闭";
                }));
        groups.forEach((name, g) -> sender.sendMessage(name + " " + g.summary()));
        if (groups.isEmpty()) sender.sendMessage("暂无在线玩家");
        if (sub.equals("diagnose")) {
            sender.sendMessage(format("最近一次主线程采样 %.3f ms，不含网络线程和事件", sampleNanos / 1e6));
            sender.sendMessage("只统计后端连接，不能判断公网是否满载。详细分类" + (until == 0 ? "未运行" : "运行中"));
            if (warned) sender.sendMessage("发生过接入异常，请查控制台");
            if (Bukkit.getAverageTickTime() >= rules.maxMspt()) sender.sendMessage("主线程负载偏高，暂停进一步降级");
        }
    }

    /** 只在管理员查询时按世界或全服汇总。 */
    private static final class Totals {
        int players, connected;
        double tx, rx, chunks;

        void add(Session s) {
            players++;
            chunks += s.rate;
            if (s.traffic != null && s.traffic.attached) {
                connected++;
                tx += s.tx;
                rx += s.rx;
            }
        }

        String summary() {
            return format("%d 人，区块 %.1f 个/秒，字节统计接入 %d 人", players, chunks, connected)
                    + (connected == 0 ? "" : format("，后端发 %.3f / 收 %.3f Mbps", tx, rx));
        }
    }

    private static String format(String pattern, Object... values) {
        return String.format(Locale.ROOT, pattern, values);
    }
}
