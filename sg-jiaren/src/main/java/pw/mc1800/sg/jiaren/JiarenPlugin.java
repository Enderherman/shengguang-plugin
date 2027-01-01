package pw.mc1800.sg.jiaren;

import net.kyori.adventure.text.minimessage.MiniMessage;
import org.bukkit.Bukkit;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.plugin.java.JavaPlugin;

import java.lang.reflect.Method;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ThreadLocalRandom;

/**
 * FakePresence 每次上线都随机抽军衔，同一个名字会变来变去。
 * 这里按「名字: 军衔」固定的表来安排谁上谁下，只调它公开的 addByName / removeByName。
 */
public final class JiarenPlugin extends JavaPlugin {

    private final Map<String, String> players = new LinkedHashMap<>();
    private final Map<String, String> ranks = new LinkedHashMap<>();
    private Object fp;
    private Method add;
    private Method remove;
    private Method online;
    private Hours hours;
    private ZoneId zone;
    private int[] change;
    private int[] rejoin;
    private int[] leaveGap;
    private String joinMessage;
    private String leaveMessage;
    private long nextChange;
    private String justLeft = "";
    private boolean started;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        var c = getConfig();
        int min = c.getInt("min-online", 6);
        Hours.Range all = new Hours.Range(min, Math.max(min, c.getInt("max-online", 7)));
        zone = ZoneId.of(c.getString("timezone", "Asia/Shanghai"));
        try {
            Map<String, String> times = new LinkedHashMap<>();
            strings(c.getConfigurationSection("times"), times);
            hours = new Hours(times, c.getString("quiet-hours", ""), all, JiarenPlugin::random);
        } catch (IllegalArgumentException e) {
            getLogger().warning("times 或 quiet-hours 写错了（" + e.getMessage() + "），全天按 min-online、max-online");
            hours = new Hours(Map.of(), "", all, JiarenPlugin::random);
        }
        change = range("change-interval-seconds", 1200, 2700);
        rejoin = range("rejoin-after-seconds", 30, 120);
        leaveGap = range("leave-gap-seconds", 180, 720);
        joinMessage = c.getString("join-message", "");
        leaveMessage = c.getString("leave-message", "");
        strings(c.getConfigurationSection("ranks"), ranks);
        strings(c.getConfigurationSection("players"), players);
        players.entrySet().removeIf(e -> {
            if (ranks.containsKey(e.getValue())) {
                return false;
            }
            getLogger().warning(e.getKey() + " 的军衔 " + e.getValue() + " 没在 ranks 里，跳过");
            return true;
        });
        // FakePresence 开服后才算真正启动，晚一点再接手
        Bukkit.getScheduler().runTaskTimer(this, this::tick, 60L, 20L);
    }

    private void tick() {
        try {
            int hour = ZonedDateTime.now(zone).getHour();
            if (!started) {
                connect();
                started = true;
                Hours.Range want = hours.at(hour);
                int n = random(want.min(), want.max());
                List<String> free = free(names());
                while (n-- > 0 && !free.isEmpty()) {
                    join(free.remove(ThreadLocalRandom.current().nextInt(free.size())), false);
                }
                schedule(change);
                getLogger().info("假人 " + names().size() + " 个在线，名单 " + players.size() + " 个，军衔固定");
                return;
            }
            long now = System.currentTimeMillis();
            Set<String> on = names();
            // 换了时段，或真人用同名号上线挤掉了假人：不等下一次换班，很快调整
            int[] gap = on.size() > hours.at(hour).max() ? leaveGap : rejoin;
            if (hours.off(hour, on.size()) && nextChange - now > gap[1] * 1000L) {
                schedule(gap);
            }
            if (now < nextChange) {
                return;
            }
            List<String> free = free(on);
            // 刚下线的尽量不要马上又上来
            if (free.size() > 1) {
                free.remove(justLeft);
            }
            int size = on.size();
            switch (hours.next(hour, size, !free.isEmpty())) {
                case JOIN -> {
                    join(free.get(ThreadLocalRandom.current().nextInt(free.size())), true);
                    size++;
                }
                case LEAVE -> {
                    List<String> l = new ArrayList<>(on);
                    justLeft = l.get(ThreadLocalRandom.current().nextInt(l.size()));
                    remove.invoke(fp, justLeft);
                    say(leaveMessage, justLeft);
                    size--;
                }
                case NONE -> {
                }
            }
            schedule(!hours.off(hour, size) ? change : size > hours.at(hour).max() ? leaveGap : rejoin);
        } catch (ReflectiveOperationException | RuntimeException e) {
            getLogger().warning("假人安排出错，5 分钟后再试：" + e + (e.getCause() == null ? "" : " / " + e.getCause()));
            nextChange = System.currentTimeMillis() + 300_000L;
            if (!started) {
                Bukkit.getScheduler().cancelTasks(this);
            }
        }
    }

    private void connect() throws ReflectiveOperationException {
        ClassLoader loader = Bukkit.getPluginManager().getPlugin("FakePresence").getClass().getClassLoader();
        Class<?> t = Class.forName("at.tomrox.fakepresence.core.FakePresence", true, loader);
        fp = t.getMethod("get").invoke(null);
        if (fp == null) {
            throw new IllegalStateException("FakePresence 没启动");
        }
        add = t.getMethod("addByName", String.class, String.class);
        remove = t.getMethod("removeByName", String.class);
        online = t.getMethod("online");
    }

    private Set<String> names() throws ReflectiveOperationException {
        Set<String> s = new HashSet<>();
        for (Object o : (List<?>) online.invoke(fp)) {
            s.add((String) o.getClass().getMethod("name").invoke(o));
        }
        return s;
    }

    private List<String> free(Set<String> on) {
        List<String> l = new ArrayList<>();
        for (String n : players.keySet()) {
            if (!on.contains(n) && Bukkit.getPlayerExact(n) == null) {
                l.add(n);
            }
        }
        return l;
    }

    private void join(String name, boolean say) throws ReflectiveOperationException {
        Object err = add.invoke(fp, name, players.get(name));
        if (err != null) {
            getLogger().warning(name + " 没加上：" + err);
        } else if (say) {
            say(joinMessage, name);
        }
    }

    private void say(String msg, String name) {
        if (msg != null && !msg.isBlank()) {
            String r = ranks.getOrDefault(players.getOrDefault(name, ""), "");
            Bukkit.broadcast(MiniMessage.miniMessage().deserialize(msg.replace("<rank>", r).replace("<name>", name)));
        }
    }

    private void schedule(int[] r) {
        nextChange = System.currentTimeMillis() + random(r[0], r[1]) * 1000L;
    }

    private int[] range(String path, int a, int b) {
        List<Integer> l = getConfig().getIntegerList(path);
        return l.size() == 2 ? new int[]{l.get(0), Math.max(l.get(0), l.get(1))} : new int[]{a, b};
    }

    private static int random(int a, int b) {
        return ThreadLocalRandom.current().nextInt(a, b + 1);
    }

    private static void strings(ConfigurationSection s, Map<String, String> to) {
        if (s != null) {
            s.getKeys(false).forEach(k -> to.put(k, s.getString(k, "")));
        }
    }
}
