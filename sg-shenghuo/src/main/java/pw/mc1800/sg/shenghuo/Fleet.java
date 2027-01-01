package pw.mc1800.sg.shenghuo;

import org.bukkit.Material;
import org.bukkit.Sound;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Player;
import org.bukkit.event.inventory.ClickType;
import org.bukkit.inventory.ItemStack;

import java.time.LocalDate;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;

/**
 * 远航商队：一人一条船，装货、出海、收货。航行按真实时间算，人不在线也在走。
 * 带回来的东西按装的货值换，货值按回收价算，所以不会比直接卖掉多赚多少。
 */
final class Fleet {

    record Loot(Material item, double price, int max) {
    }

    record Relic(String id, String name, Material look, String story) {
    }

    record Route(String id, String name, Material icon, int minutes, int level, List<Integer> hold, List<String> cargo, String crew, int crewAmount,
                 List<Loot> loot, double relicChance, int relicSure, List<Relic> relics, List<String> logs, List<String> commands,
                 List<String> text, List<String> title, String titleName) {
    }

    private final ShenghuoPlugin plugin;
    private final Map<String, Route> routes = new LinkedHashMap<>();
    private final Set<UUID> told = new HashSet<>();

    Fleet(ShenghuoPlugin plugin) {
        this.plugin = plugin;
    }

    int size() {
        return routes.size();
    }

    void load() {
        routes.clear();
        ConfigurationSection all = plugin.getConfig().getConfigurationSection("fleet.routes");
        for (String id : all == null ? List.<String>of() : List.copyOf(all.getKeys(false))) {
            ConfigurationSection s = all.getConfigurationSection(id);
            try {
                List<Loot> loot = new ArrayList<>();
                for (String l : s.getStringList("loot")) {
                    String[] a = l.trim().split("\\s+");
                    Loot x = new Loot(Material.valueOf(a[0]), Double.parseDouble(a[1]), Integer.parseInt(a[2]));
                    if (x.price * 1.0 < plugin.prices().of(a[0]) || x.price <= 0) { // 换回来再卖掉不能赚
                        plugin.getLogger().warning("航线 " + id + " 的 " + a[0] + " 定价 " + x.price + " 比回收价还低，先不给");
                        continue;
                    }
                    loot.add(x);
                }
                List<Relic> relics = new ArrayList<>();
                for (String r : s.getStringList("relics").stream().limit(8).toList()) {
                    String[] a = r.split("\\|");
                    relics.add(new Relic(a[0].trim(), a[1].trim(), plugin.material(a[2].trim()), a[3].trim()));
                }
                s.getStringList("cargo").stream().filter(c -> plugin.group(c) == null).forEach(c -> plugin.getLogger().warning("航线 " + id + " 的货 " + c + " 没写在 groups 里"));
                routes.put(id, new Route(id, s.getString("name", id), plugin.material(s.getString("icon")), s.getInt("minutes"), s.getInt("level", 1),
                        s.getIntegerList("hold"), s.getStringList("cargo").stream().filter(c -> plugin.group(c) != null).limit(14).toList(),
                        s.getString("crew", ""), s.getInt("crew-amount"), loot, s.getDouble("relic-chance"), s.getInt("relic-sure", 5), relics,
                        s.getStringList("logs"), s.getStringList("commands"), s.getStringList("text"), s.getStringList("title-commands"), s.getString("title-name", "")));
            } catch (RuntimeException e) {
                plugin.getLogger().warning("航线 " + id + " 写错了，先不开：" + e);
            }
        }
    }

    private ConfigurationSection data(Player p) {
        return plugin.data(p.getUniqueId(), "fleet");
    }

    private int level(Player p) {
        return Math.max(1, data(p).getInt("level", 1));
    }

    private int top() {
        return plugin.getConfig().getMapList("fleet.upgrades").size() + 1;
    }

    private int hold(Route r, int level) {
        return r.hold().get(Math.clamp(level - 1, 0, r.hold().size() - 1));
    }

    /** 船在海上还要多少毫秒；没出海返回 -1，到了返回 0。 */
    private long left(Player p) {
        long at = data(p).getLong("arrive");
        return at == 0 ? -1 : Math.max(0, at - System.currentTimeMillis());
    }

    private static String time(long ms) {
        long m = (ms + 59_999) / 60_000;
        return (m >= 60 ? m / 60 + " 小时 " : "") + m % 60 + " 分钟";
    }

    private static String length(int minutes) {
        return minutes % 60 == 0 ? minutes / 60 + " 小时" : minutes + " 分钟";
    }

    /** 船到了就说一声，每次上线最多说一遍。 */
    void second(Player p) {
        if (left(p) == 0 && told.add(p.getUniqueId())) {
            p.sendMessage(Text.c("&3[商队] &f你的船靠岸了！&a点这里收货 &7/shangdui").clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/shangdui")));
            p.playSound(p, Sound.BLOCK_BELL_USE, 0.6f, 1);
        }
    }

    void left(UUID id) {
        told.remove(id);
    }

    void hurry(Player p) {
        if (left(p) > 0) {
            data(p).set("arrive", System.currentTimeMillis());
            plugin.dirty();
        }
    }

    // ---------- 主界面 ----------

    void open(Player p) {
        String need = plugin.getConfig().getString("fleet.need", "");
        int state = plugin.building(p, need);
        if (state != 0) {
            p.sendMessage(Text.c(plugin.getConfig().getString(state == 1 ? "fleet.not-built" : "fleet.not-enough", "&c还不能用。")));
            return;
        }
        Gui g = new Gui(p, "远航商队", "shangdui");
        ConfigurationSection d = data(p);
        int lv = level(p);
        g.set(4, Material.OAK_CHEST_BOAT, "&b&l我的商船", List.of("&f船的等级：&e" + lv + " &7/ " + top(),
                "&f装上货派出去，到时间就带着", "&f外地的东西回来。", "", "&f你下线了，船也照样在走。", "&f一次只能跑一趟。"), null);
        long left = left(p);
        boolean loot = d.getConfigurationSection("loot") != null && !d.getConfigurationSection("loot").getKeys(false).isEmpty();
        if (left >= 0) {
            Route r = routes.get(d.getString("route", ""));
            String name = r == null ? "" : r.name();
            g.set(22, left == 0 ? Material.BELL : Material.CLOCK, left == 0 ? "&a&l靠岸了，点击收货" : "&b&l正在航行", left == 0
                    ? List.of("&f从" + name + "&f回来了。")
                    : List.of("&f航线：" + name, "&f还有 &e" + time(left) + " &f靠岸", "", "&7到时间会在聊天框告诉你"), left == 0 ? t -> arrive(p) : t -> open(p));
        } else if (loot) {
            g.set(22, Material.CHEST, "&a&l船上还有东西", List.of("&f上次背包装不下，剩下的还在船上。", "&f腾出位置，点击继续搬。"), t -> {
                unload(p);
                open(p);
            });
        } else {
            int[] at = {20, 22, 24, 21, 23};
            int i = 0;
            for (Route r : routes.values()) {
                List<String> lore = new ArrayList<>();
                r.text().forEach(t -> lore.add("&f" + t));
                lore.add("");
                lore.add("&f来回 &e" + length(r.minutes()));
                lore.add("&f这条船能装值 &e" + Text.num(hold(r, lv)) + " &f金币的货");
                if (r.crewAmount() > 0) {
                    lore.add("&f另外要带 &e" + plugin.group(r.crew()).name() + " ×" + r.crewAmount());
                }
                lore.add("&f这条航线的异乡风物：&e" + relics(p, r) + " &7/ " + r.relics().size());
                lore.add("");
                boolean ok = lv >= r.level();
                lore.add(ok ? "&a点击去装货" : "&c商船要升到 " + r.level() + " 级");
                g.set(at[i++ % at.length], r.icon(), r.name(), lore, ok ? t -> load(p, r) : null);
            }
        }
        g.set(38, Material.ANVIL, "&6升级商船", upgradeText(p), t -> {
            upgrade(p);
            open(p);
        });
        g.set(40, Material.WRITABLE_BOOK, "&e航海日志", List.of("&f最近几趟路上遇到的事。", "", "&a点击查看"), t -> logs(p));
        int all = routes.values().stream().mapToInt(r -> r.relics().size()).sum();
        g.set(42, Material.SPYGLASS, "&d异乡风物", List.of("&f远方带回来的稀罕玩意儿，", "&f得到一件点亮一格。", "&f集齐一条航线给一个称号。", "", "&f已经有 &e" + routes.values().stream().mapToInt(r -> relics(p, r)).sum() + " &7/ " + all, "&a点击查看"), t -> relicBook(p));
        g.open();
    }

    private int relics(Player p, Route r) {
        List<String> have = data(p).getStringList("relics");
        return (int) r.relics().stream().filter(x -> have.contains(r.id() + "/" + x.id())).count();
    }

    // ---------- 升级 ----------

    private Map<?, ?> nextUpgrade(Player p) {
        var all = plugin.getConfig().getMapList("fleet.upgrades");
        int i = level(p) - 1;
        return i < all.size() ? all.get(i) : null;
    }

    private static Map<String, Integer> cost(Map<?, ?> up) {
        Map<String, Integer> m = new LinkedHashMap<>();
        for (Object o : (List<?>) up.get("items")) {
            String[] a = o.toString().trim().split("\\s+");
            m.put(a[0], Integer.parseInt(a[1]));
        }
        return m;
    }

    private List<String> upgradeText(Player p) {
        Map<?, ?> up = nextUpgrade(p);
        if (up == null) {
            return List.of("&a已经是最大的船了。");
        }
        int lv = level(p);
        List<String> l = new ArrayList<>(List.of("&f升到 &e" + (lv + 1) + " 级&f，能装的货变多："));
        routes.values().stream().filter(r -> r.level() <= lv + 1).forEach(r -> l.add("&7 " + r.name() + (r.level() == lv + 1 ? " &e新开&f，能装 &a" : " &f" + Text.num(hold(r, lv)) + " → &a") + Text.num(hold(r, lv + 1))));
        l.add("");
        l.add("&f要用：");
        l.add("&7 - &6" + Text.num(((Number) up.get("money")).longValue()) + " 金币");
        cost(up).forEach((k, n) -> {
            Group g = plugin.group(k);
            int have = g == null ? 0 : g.count(p);
            l.add("&7 - " + (have >= n ? "&a" : "&c") + (g == null ? k : g.name()) + " " + Math.min(have, n) + " / " + n);
        });
        l.add("");
        l.add(left(p) >= 0 ? "&c船在外面，回来才能升级" : "&a点击升级");
        return l;
    }

    private void upgrade(Player p) {
        Map<?, ?> up = nextUpgrade(p);
        if (up == null || left(p) >= 0) {
            return;
        }
        Map<String, Integer> cost = cost(up);
        if (cost.entrySet().stream().anyMatch(e -> plugin.group(e.getKey()) == null || plugin.group(e.getKey()).count(p) < e.getValue())) {
            p.sendMessage(Text.c("&3[商队] &c材料还不够，要放在背包里。"));
            return;
        }
        if (!plugin.pay(p, ((Number) up.get("money")).doubleValue())) {
            p.sendMessage(Text.c("&3[商队] &c金币不够。"));
            return;
        }
        cost.forEach((k, n) -> plugin.group(k).take(p, n));
        data(p).set("level", level(p) + 1);
        plugin.save();
        plugin.getLogger().info(p.getName() + " 的商船升到 " + level(p) + " 级");
        p.sendMessage(Text.c("&3[商队] &a商船升到 " + level(p) + " 级了！"));
        p.playSound(p, Sound.BLOCK_ANVIL_USE, 0.6f, 1.2f);
    }

    // ---------- 装货 ----------

    private double value(ConfigurationSection hold) {
        return hold == null ? 0 : hold.getKeys(false).stream().mapToDouble(k -> plugin.prices().of(k) * hold.getInt(k)).sum();
    }

    private double value(ConfigurationSection hold, Group c) {
        return hold == null ? 0 : hold.getKeys(false).stream().filter(c.items()::contains).mapToDouble(k -> plugin.prices().of(k) * hold.getInt(k)).sum();
    }

    /** 一类货最多装半船，船上至少要有两类。 */
    private double room(Player p, Route r, Group c) {
        ConfigurationSection h = data(p).getConfigurationSection("hold");
        int max = hold(r, level(p));
        return Math.min(max - value(h), max / 2.0 - value(h, c));
    }

    private void load(Player p, Route r) {
        ConfigurationSection d = data(p);
        if (left(p) >= 0 || level(p) < r.level()) {
            open(p);
            return;
        }
        if (!r.id().equals(d.getString("loading", r.id()))) { // 换了航线，原来装的先退下来
            giveBack(p);
        }
        d.set("loading", r.id());
        ConfigurationSection h = d.getConfigurationSection("hold");
        int max = hold(r, level(p));
        double v = value(h);
        Gui g = new Gui(p, "装货", "zhuanghuo");
        g.set(4, r.icon(), r.name(), List.of("&f来回 &e" + length(r.minutes()), "&f装的货越多，带回来的越多。", "&f一类货最多装半船，想装满要两类以上。"), null);
        int slot = 10;
        for (String id : r.cargo()) {
            Group c = plugin.group(id);
            List<String> lore = new ArrayList<>();
            c.text().forEach(t -> lore.add("&7" + t));
            lore.add("");
            lore.add("&f背包里有 &e" + Text.num(c.count(p)) + " &f个");
            lore.add("&f船上装了值 &e" + Text.num((long) value(h, c)) + " &7/ " + Text.num(max / 2) + " &f金币的");
            lore.add("");
            lore.add("&a左键装一组，右键能装多少装多少");
            g.set(slot, c.icon(), "&f" + c.name(), lore, t -> {
                stow(p, r, c, t == ClickType.RIGHT || t == ClickType.SHIFT_RIGHT ? Integer.MAX_VALUE : 64);
                load(p, r);
            });
            slot += slot == 16 ? 3 : 1;
        }
        List<String> cabin = new ArrayList<>(List.of("&f已经装了值 &e" + Text.num((long) v) + " &7/ " + Text.num(max) + " &f金币的货", Text.bar(v / max)));
        if (h != null && !h.getKeys(false).isEmpty()) {
            cabin.add("");
            cabin.add("&c点击全部搬下来");
        }
        g.set(38, Material.BARREL, "&b货舱", cabin, t -> {
            giveBack(p);
            load(p, r);
        });
        double least = max * plugin.getConfig().getDouble("fleet.least", 0.3);
        List<String> go = new ArrayList<>();
        Group crew = r.crewAmount() > 0 ? plugin.group(r.crew()) : null;
        boolean fed = crew == null || crew.count(p) >= r.crewAmount();
        if (crew != null) {
            go.add("&f船员口粮：" + (fed ? "&a" : "&c") + crew.name() + " " + Math.min(crew.count(p), r.crewAmount()) + " / " + r.crewAmount());
            crew.text().forEach(t -> go.add("&7" + t));
            go.add("");
        }
        boolean enough = v >= least;
        go.add(!enough ? "&c至少要装值 " + Text.num((long) Math.ceil(least)) + " 金币的货" : !fed ? "&c船员口粮不够，放在背包里就行" : "&a点击出发，" + length(r.minutes()) + "后回来");
        g.set(42, Material.OAK_BOAT, "&a&l出海", go, enough && fed ? t -> sail(p, r) : null);
        g.back(() -> open(p));
        g.open();
    }

    /** 从背包搬上船，一样一样按价钱算，不超过剩下的位置。 */
    private void stow(Player p, Route r, Group c, int max) {
        if (left(p) >= 0) {
            return;
        }
        ConfigurationSection d = data(p);
        ConfigurationSection h = d.getConfigurationSection("hold") == null ? d.createSection("hold") : d.getConfigurationSection("hold");
        int want = max;
        int moved = 0;
        boolean full = false;
        ItemStack[] all = p.getInventory().getStorageContents();
        for (int i = 0; i < all.length && want > 0; i++) {
            if (!c.has(all[i])) {
                continue;
            }
            String id = Prices.id(all[i]);
            double one = plugin.prices().of(id);
            if (one <= 0) {
                continue;
            }
            int n = (int) Math.min(Math.min(want, all[i].getAmount()), Math.floor(room(p, r, c) / one + 1e-6));
            if (n <= 0) {
                full = true;
                continue;
            }
            all[i].setAmount(all[i].getAmount() - n);
            if (all[i].getAmount() <= 0) {
                all[i] = null;
            }
            h.set(id, h.getInt(id) + n);
            want -= n;
            moved += n;
        }
        p.getInventory().setStorageContents(all);
        if (moved > 0) {
            plugin.dirty();
            p.playSound(p, Sound.ITEM_BUNDLE_INSERT, 1, 1);
        } else {
            p.sendActionBar(Text.c(full ? "&c这类货已经装够半船了，换一类吧" : "&c背包里没有这类东西（改过名、附过魔的不收）"));
        }
    }

    private void giveBack(Player p) {
        ConfigurationSection d = data(p);
        ConfigurationSection h = d.getConfigurationSection("hold");
        if (h == null || left(p) >= 0) {
            return;
        }
        Map<String, Integer> all = new LinkedHashMap<>();
        h.getKeys(false).forEach(k -> all.put(k, h.getInt(k)));
        d.set("hold", null);
        plugin.dirty();
        all.forEach((k, n) -> give(p, Prices.material(k), n));
    }

    private void give(Player p, Material m, int n) {
        for (int left = n; left > 0; left -= m.getMaxStackSize()) {
            plugin.give(p, new ItemStack(m, Math.min(left, m.getMaxStackSize())));
        }
    }

    private void sail(Player p, Route r) {
        ConfigurationSection d = data(p);
        ConfigurationSection h = d.getConfigurationSection("hold");
        double v = value(h);
        if (left(p) >= 0 || v < hold(r, level(p)) * plugin.getConfig().getDouble("fleet.least", 0.3)) {
            return;
        }
        if (r.crewAmount() > 0) {
            Group crew = plugin.group(r.crew());
            if (crew.count(p) < r.crewAmount()) {
                return;
            }
            crew.take(p, r.crewAmount());
        }
        d.set("hold", null);
        d.set("loading", null);
        d.set("route", r.id());
        d.set("value", v);
        d.set("arrive", System.currentTimeMillis() + r.minutes() * 60_000L);
        d.set("trips", d.getInt("trips") + 1);
        plugin.save();
        told.remove(p.getUniqueId());
        plugin.getLogger().info(p.getName() + " 出海 " + r.id() + "，货值 " + (int) v);
        p.closeInventory();
        p.sendMessage(Text.c("&3[商队] &f商船出发去" + r.name() + "&f了，&e" + length(r.minutes()) + "&f后回来。下线也没关系。"));
        p.playSound(p, Sound.ENTITY_BOAT_PADDLE_WATER, 1, 0.8f);
    }

    // ---------- 收货 ----------

    private void arrive(Player p) {
        ConfigurationSection d = data(p);
        if (left(p) != 0) {
            return;
        }
        Route r = routes.get(d.getString("route", ""));
        double v = d.getDouble("value");
        d.set("arrive", null);
        d.set("value", null);
        if (r == null) { // 航线被改没了，货值折成金币还给人
            plugin.save();
            plugin.earn(p, Math.floor(v));
            return;
        }
        Map<Material, Integer> loot = loot(r, v * (1 + plugin.getConfig().getDouble("fleet.bonus", 0.05) + 0.02 * level(p)));
        loot.forEach((m, n) -> d.set("loot." + m.name(), n));
        Relic found = relic(d, r);
        String story = r.logs().isEmpty() ? "" : r.logs().get(ThreadLocalRandom.current().nextInt(r.logs().size()));
        List<String> log = new ArrayList<>(d.getStringList("log"));
        log.addFirst(LocalDate.now(ZoneId.of("Asia/Shanghai")) + "|" + r.id() + "|" + story + "|" + (found == null ? "" : found.name()));
        d.set("log", log.subList(0, Math.min(14, log.size())));
        boolean done = found != null && relics(p, r) == r.relics().size();
        plugin.save();
        plugin.getLogger().info(p.getName() + " 收货 " + r.id() + " " + loot + (found == null ? "" : " 风物 " + found.id()));
        p.sendMessage(Text.c("&3[商队] &f" + story));
        plugin.run(p, r.commands());
        plugin.pets().found(p, "voyage");
        if (found != null) {
            p.sendMessage(Text.c("&3[商队] &d船上多了一件异乡风物：&f" + found.name() + " &7" + found.story()));
            p.playSound(p, Sound.UI_TOAST_CHALLENGE_COMPLETE, 0.5f, 1.2f);
        }
        if (done) {
            plugin.run(p, r.title());
            p.sendMessage(Text.c("&3[商队] &e" + r.name() + "&e的异乡风物集齐了！得到称号 " + r.titleName()));
        }
        unload(p);
        open(p);
    }

    /** 先挑几样，再把货值花在这几样上。 */
    static Map<Material, Integer> loot(Route r, double budget) {
        List<Loot> pool = new ArrayList<>(r.loot());
        Collections.shuffle(pool);
        pool = new ArrayList<>(pool.subList(0, Math.min(5, pool.size())));
        r.loot().stream().min(java.util.Comparator.comparingDouble(Loot::price)).ifPresent(pool::add); // 零头用最便宜的补上
        Map<Material, Integer> got = new LinkedHashMap<>();
        double left = budget;
        for (int i = 0; i < 300; i++) {
            double now = left;
            List<Loot> can = pool.stream().filter(l -> l.price() <= now).toList();
            if (can.isEmpty()) {
                break;
            }
            Loot l = can.get(ThreadLocalRandom.current().nextInt(can.size()));
            int n = (int) Math.min(1 + ThreadLocalRandom.current().nextInt(l.max()), Math.floor(left / l.price()));
            got.merge(l.item(), n, Integer::sum);
            left -= n * l.price();
        }
        return got;
    }

    /** 没得到过的里面挑一件；连着几趟没有，下一趟一定有。 */
    private Relic relic(ConfigurationSection d, Route r) {
        List<String> have = new ArrayList<>(d.getStringList("relics"));
        List<Relic> rest = r.relics().stream().filter(x -> !have.contains(r.id() + "/" + x.id())).toList();
        if (rest.isEmpty()) {
            return null;
        }
        int miss = d.getInt("miss." + r.id()) + 1;
        if (miss < r.relicSure() && ThreadLocalRandom.current().nextDouble() >= r.relicChance()) {
            d.set("miss." + r.id(), miss);
            return null;
        }
        d.set("miss." + r.id(), null);
        Relic x = rest.get(ThreadLocalRandom.current().nextInt(rest.size()));
        have.add(r.id() + "/" + x.id());
        d.set("relics", have);
        return x;
    }

    /** 搬到背包，装不下的留在船上。 */
    private void unload(Player p) {
        ConfigurationSection d = data(p);
        ConfigurationSection s = d.getConfigurationSection("loot");
        if (s == null) {
            return;
        }
        boolean rest = false;
        for (String k : List.copyOf(s.getKeys(false))) {
            Material m = Prices.material(k);
            int n = s.getInt(k);
            while (n > 0) {
                int part = Math.min(n, m.getMaxStackSize());
                int no = p.getInventory().addItem(new ItemStack(m, part)).values().stream().mapToInt(ItemStack::getAmount).sum();
                n -= part - no;
                if (no > 0) {
                    break;
                }
            }
            s.set(k, n > 0 ? n : null);
            rest |= n > 0;
        }
        if (!rest) {
            d.set("loot", null);
        }
        plugin.save();
        p.sendMessage(Text.c(rest ? "&3[商队] &e背包满了，剩下的还在船上，腾出位置再来搬。" : "&3[商队] &a货都搬进背包了。"));
    }

    // ---------- 日志和风物 ----------

    private void logs(Player p) {
        Gui g = new Gui(p, "航海日志", "hanghairizhi");
        List<String> log = data(p).getStringList("log");
        int slot = 10;
        for (String l : log) {
            String[] a = l.split("\\|", -1);
            Route r = routes.get(a[1]);
            List<String> lore = new ArrayList<>(List.of("&7" + a[0], "&f" + a[2]));
            if (!a[3].isEmpty()) {
                lore.add("&d带回了：" + a[3]);
            }
            g.set(slot, r == null ? Material.PAPER : r.icon(), r == null ? "&f旧航线" : r.name(), lore, null);
            slot += slot == 16 ? 3 : 1;
        }
        if (log.isEmpty()) {
            g.set(22, Material.PAPER, "&7还没出过海", List.of("&f跑完一趟，这里就会记上一笔。"), null);
        }
        g.back(() -> open(p));
        g.open();
    }

    private void relicBook(Player p) {
        Gui g = new Gui(p, "异乡风物", "fengwu");
        List<String> have = data(p).getStringList("relics");
        int row = 0;
        for (Route r : routes.values()) {
            int base = 9 + row * 9;
            g.set(base, r.icon(), r.name(), List.of("&f已经有 &e" + relics(p, r) + " &7/ " + r.relics().size(), "&f集齐得到称号 " + r.titleName(), "&7不会重复给已经有的"), null);
            int i = 0;
            for (Relic x : r.relics()) {
                int slot = base + 1 + i; // 一条航线正好 8 件，一行
                g.set(slot, have.contains(r.id() + "/" + x.id()) ? Gui.item(x.look(), "&d" + x.name(), List.of("&7" + x.story()))
                        : Gui.locked(List.of("&f跑" + r.name() + "&f，船回来时偶尔会带上")), null);
                i++;
            }
            row++;
        }
        g.back(() -> open(p));
        g.open();
    }
}
