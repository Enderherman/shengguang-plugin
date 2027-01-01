package pw.mc1800.sg.taoyuan;

import net.kyori.adventure.text.Component;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.Sound;
import org.bukkit.World;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import pw.mc1800.sg.yaml.SafeYaml;

import java.io.File;
import java.io.IOException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;
import java.util.logging.Level;
import java.util.random.RandomGenerator;

/** 亲手收庄稼掉的珍品和作物王：图鉴、每周比最重。食肆没盖好也掉。物品是 MythicMobs 的 SG_Cai_编号。 */
final class Crops {

    /** when：空 = 随时，day / night / rain。只有作物王有重量（斤）。 */
    record Find(String id, String name, boolean king, String when, double min, double max) {

        boolean now(boolean night, boolean rain) {
            return switch (when) {
                case "night" -> night;
                case "day" -> !night;
                case "rain" -> rain;
                default -> true;
            };
        }

        String hint() {
            return switch (when) {
                case "night" -> "只在晚上";
                case "day" -> "只在白天";
                case "rain" -> "只在下雨";
                default -> "随时";
            };
        }

        /** 重的少，保留一位小数。 */
        double roll(RandomGenerator r) {
            return Math.max(0.1, Math.round((min + (max - min) * Math.pow(r.nextDouble(), 2.2)) * 10) / 10.0);
        }

        String item() {
            return "SG_Cai_" + id;
        }
    }

    record Crop(String id, String name, Material block, Material icon, List<Find> finds) {

        /** 先抽是不是王，再抽珍品；这会儿没有能出的就什么都不掉。 */
        Find pick(boolean night, boolean rain, double rare, double king, RandomGenerator r) {
            double d = r.nextDouble();
            if (d >= king + rare) {
                return null;
            }
            List<Find> can = finds.stream().filter(f -> f.king() == d < king && f.now(night, rain)).toList();
            return can.isEmpty() ? null : can.get(r.nextInt(can.size()));
        }
    }

    private record Spot(UUID world, int x, int y, int z) {
    }

    private final TaoyuanPlugin plugin;
    private final File file;
    private final YamlConfiguration y;
    private final Map<Material, Crop> crops = new LinkedHashMap<>();
    /** 收过的格子到什么时候才又算数，防止催熟连刷。 */
    private final Map<Spot, Long> used = new HashMap<>();
    private boolean dirty;

    Crops(TaoyuanPlugin plugin) {
        this.plugin = plugin;
        file = new File(plugin.getDataFolder(), "crops.yml");
        y = SafeYaml.load(file, plugin.getLogger());
        load();
    }

    void load() {
        crops.clear();
        ConfigurationSection all = plugin.getConfig().getConfigurationSection("crops.list");
        for (String id : all == null ? List.<String>of() : List.copyOf(all.getKeys(false))) {
            ConfigurationSection s = all.getConfigurationSection(id);
            try {
                List<Find> finds = new ArrayList<>();
                ConfigurationSection fs = s.getConfigurationSection("finds");
                for (String f : fs.getKeys(false)) { // 名字 rare [day|night|rain]，或 名字 king 最轻 最重
                    String[] a = fs.getString(f).trim().split("\\s+");
                    boolean king = a[1].equals("king");
                    finds.add(new Find(f, a[0], king, !king && a.length > 2 ? a[2] : "", king ? Double.parseDouble(a[2]) : 0, king ? Double.parseDouble(a[3]) : 0));
                }
                Crop c = new Crop(id, s.getString("name", id), Material.valueOf(s.getString("block")), Material.valueOf(s.getString("icon")), finds);
                crops.put(c.block(), c);
            } catch (RuntimeException e) {
                plugin.getLogger().warning("庄稼 " + id + " 写错了，先不放：" + e.getMessage());
            }
        }
    }

    boolean enabled() {
        return plugin.getConfig().getBoolean("crops.enabled", true) && !crops.isEmpty() && plugin.mythic();
    }

    int kinds() {
        return crops.values().stream().mapToInt(c -> c.finds().size()).sum();
    }

    // ---------- 收 ----------

    /** 这一格算不算数：同一格隔一阵才算一次。 */
    boolean fresh(Location l) {
        long now = System.currentTimeMillis();
        Spot s = new Spot(l.getWorld().getUID(), l.getBlockX(), l.getBlockY(), l.getBlockZ());
        Long until = used.get(s);
        if (until != null && until > now) {
            return false;
        }
        used.put(s, now + plugin.getConfig().getLong("crops.cooldown-minutes", 10) * 60_000L);
        return true;
    }

    void harvested(Player p, Material block) {
        Crop c = crops.get(block);
        if (c == null || !enabled()) {
            return;
        }
        World w = p.getWorld();
        ThreadLocalRandom r = ThreadLocalRandom.current();
        boolean night = w.getTime() >= 13000 && w.getTime() < 23000;
        Find f = c.pick(night, w.hasStorm(), plugin.getConfig().getDouble("crops.rare-chance", 0.01), plugin.getConfig().getDouble("crops.king-chance", 0.0005), r);
        if (f != null) {
            found(p, c, f, f.king() ? f.roll(r) : 0);
        }
    }

    void found(Player p, Crop c, Find f, double jin) {
        ItemStack it = MythicHook.make(f.item());
        if (it == null) {
            plugin.getLogger().warning("MythicMobs 里没有 " + f.item());
            return;
        }
        plugin.items().give(p, it);
        UUID id = p.getUniqueId();
        boolean first = count(id, f) == 0;
        y.set("players." + id + ".name", p.getName());
        y.set(at(id, f) + "n", count(id, f) + 1);
        dirty = true;
        String name = (f.king() ? "&6&l" : "&b") + f.name();
        if (f.king()) {
            king(p, c, f, jin);
            Bukkit.broadcast(Text.c("&a[种地] &e" + p.getName() + " &f收" + c.name() + "时挖到了作物王 " + name + " &e" + jin + " 斤&f！"));
        } else {
            p.sendMessage(Text.c("&a[种地] &f收到珍品 " + name + "&f，能做珍馐，也能用 &a/hs &f卖。"));
        }
        p.playSound(p.getLocation(), f.king() ? Sound.UI_TOAST_CHALLENGE_COMPLETE : Sound.ENTITY_PLAYER_LEVELUP, 0.6f, 1.6f);
        if (first) {
            p.sendMessage(Text.c("&a[种地] &f农书新记了一种：" + name + "&f，" + c.name() + " &a" + have(id, c) + "&7/" + c.finds().size() + " &7输入 &a/nongshu &7查看"));
            rewards(p, c);
        }
    }

    private void king(Player p, Crop c, Find f, double jin) {
        String mine = at(p.getUniqueId(), f) + "max";
        if (jin > y.getDouble(mine)) {
            y.set(mine, jin);
        }
        String rec = "record." + c.id() + ".";
        if (jin > y.getDouble(rec + "jin")) {
            y.set(rec + "jin", jin);
            y.set(rec + "name", p.getName());
        }
        String week = "week." + week() + "." + c.id() + ".";
        if (jin > y.getDouble(week + "jin")) {
            y.set(week + "jin", jin);
            y.set(week + "name", p.getName());
            y.set(week + "id", p.getUniqueId().toString());
        }
    }

    private void rewards(Player p, Crop c) {
        UUID id = p.getUniqueId();
        save(); // 先记上再发，免得重复发
        if (have(id, c) == c.finds().size() && claim(id, c.id())) {
            commands("crops.reward.one.commands", p);
            Bukkit.broadcast(Text.c("&a[种地] &e" + p.getName() + " &f集齐了" + c.name() + "的 " + c.finds().size() + " 种珍品！"));
            p.sendMessage(Text.c("&a[种地] &f奖励：" + plugin.getConfig().getString("crops.reward.one.text", "")));
        }
        if (total(id) == kinds() && claim(id, "all")) {
            commands("crops.reward.all.commands", p);
            Bukkit.broadcast(Text.c("&a[种地] &6&l" + p.getName() + " 集齐了全部 " + kinds() + " 种珍品和作物王！"));
            p.sendMessage(Text.c("&a[种地] &f奖励：" + plugin.getConfig().getString("crops.reward.all.text", "")));
        }
    }

    private void commands(String path, Player p) {
        plugin.getConfig().getStringList(path).forEach(c -> plugin.reward(p.getUniqueId(), c));
    }

    private boolean claim(UUID p, String what) {
        if (y.getBoolean("players." + p + ".claimed." + what)) {
            return false;
        }
        y.set("players." + p + ".claimed." + what, true);
        save();
        return true;
    }

    private static String at(UUID p, Find f) {
        return "players." + p + ".finds." + f.id() + ".";
    }

    private int count(UUID p, Find f) {
        return y.getInt(at(p, f) + "n");
    }

    private int have(UUID p, Crop c) {
        return (int) c.finds().stream().filter(f -> count(p, f) > 0).count();
    }

    private int total(UUID p) {
        return crops.values().stream().mapToInt(c -> have(p, c)).sum();
    }

    // ---------- 每周比最重 ----------

    private static String week() {
        return Orders.week(LocalDate.now(Season.ZONE));
    }

    /** 每分钟一次：清掉过期的格子，过了周一给上周最重的发奖。 */
    void minute() {
        long now = System.currentTimeMillis();
        used.values().removeIf(t -> t <= now);
        settle();
        if (dirty) {
            save();
        }
    }

    private void settle() {
        ConfigurationSection weeks = y.getConfigurationSection("week");
        long money = plugin.getConfig().getLong("crops.week-money", 2000);
        for (String w : weeks == null ? List.<String>of() : List.copyOf(weeks.getKeys(false))) {
            if (w.compareTo(week()) >= 0) {
                continue;
            }
            List<String> won = new ArrayList<>();
            List<UUID> pay = new ArrayList<>();
            for (Crop c : crops.values()) {
                String at = "week." + w + "." + c.id() + ".";
                if (y.getDouble(at + "jin") > 0) {
                    won.add(c.name() + " &e" + y.getString(at + "name") + " &f" + y.getDouble(at + "jin") + " 斤");
                    pay.add(UUID.fromString(y.getString(at + "id")));
                }
            }
            Map<String, Object> old = weeks.getConfigurationSection(w).getValues(true);
            y.set("week." + w, null);
            if (!save()) { // 存不下去就先不发，放回去下一分钟再试
                old.forEach((k, v) -> {
                    if (!(v instanceof ConfigurationSection)) {
                        y.set("week." + w + "." + k, v);
                    }
                });
                return;
            }
            pay.forEach(id -> plugin.deposit(Bukkit.getOfflinePlayer(id), money));
            plugin.getLogger().info("作物王周奖 " + w + "：" + won);
            if (!won.isEmpty()) {
                Bukkit.broadcast(Text.c("&a[种地] &f上周最重的作物王：" + String.join("&f，", won) + "&f。每种 &6" + Text.num(money) + " 金币&f。"));
            }
        }
    }

    boolean save() {
        try {
            SafeYaml.save(y, file);
            dirty = false;
            return true;
        } catch (IOException e) {
            dirty = true;
            plugin.getLogger().log(Level.SEVERE, "crops.yml 存不下去", e);
            return false;
        }
    }

    // ---------- 农书 ----------

    /** 三行两列，每种作物四格：作物、两种珍品、作物王。 */
    void fill(org.bukkit.inventory.Inventory inv, Player p) {
        UUID id = p.getUniqueId();
        int n = 0;
        for (Crop c : crops.values()) {
            if (n >= 6) {
                break;
            }
            int slot = 9 + n / 2 * 9 + n % 2 * 5;
            n++;
            boolean got = y.getBoolean("players." + id + ".claimed." + c.id());
            inv.setItem(slot, Text.icon(c.icon(), Text.c("&a&l" + c.name()), List.of(
                    Text.c("&f农书 &a" + have(id, c) + "&7/" + c.finds().size()),
                    Text.c(got ? "&a✔ 集齐奖励已领" : "&f集齐奖励：" + plugin.getConfig().getString("crops.reward.one.text", ""))), have(id, c) == c.finds().size()));
            int k = 1;
            for (Find f : c.finds()) {
                if (k <= 3) {
                    inv.setItem(slot + k++, icon(id, c, f));
                }
            }
        }
        inv.setItem(4, Text.icon(Material.WRITABLE_BOOK, Text.c("&a&l农书 &a" + total(id) + "&7/" + kinds()), List.of(
                Text.c("&f亲手收成熟的庄稼，偶尔会收到珍品，"),
                Text.c("&f极少数时候会收到作物王。"),
                Text.c("&f机器、水流、村民收的都不算。"),
                Text.c("&7同一格地 " + plugin.getConfig().getLong("crops.cooldown-minutes", 10) + " 分钟只算一次，催熟连收没有用。"),
                Text.c("&f珍品能做珍馐，也能用 &a/hs &f卖。"),
                Text.c(""),
                Text.c(y.getBoolean("players." + id + ".claimed.all") ? "&a✔ 全部集齐" : "&f全部集齐：" + plugin.getConfig().getString("crops.reward.all.text", ""))), false));
        List<Component> top = new ArrayList<>();
        top.add(Text.c("&f每种作物本周最重的一个，下周一给 &6" + Text.num(plugin.getConfig().getLong("crops.week-money", 2000)) + " 金币"));
        for (Crop c : crops.values()) {
            String w = "week." + week() + "." + c.id() + ".";
            top.add(Text.c("&f" + c.name() + " " + (y.getDouble(w + "jin") > 0 ? "&e" + y.getDouble(w + "jin") + " 斤 &a" + y.getString(w + "name") : "&8还没有人收到")));
        }
        inv.setItem(42, Text.icon(Material.GOLDEN_HOE, Text.c("&6&l本周最重"), top, false));
    }

    private ItemStack icon(UUID id, Crop c, Find f) {
        int n = count(id, f);
        List<Component> lore = new ArrayList<>();
        lore.add(Text.c((f.king() ? "&6&l作物王" : "&b珍品") + " &7· 收" + c.name() + "时，" + f.hint() + "能收到"));
        if (f.king()) {
            lore.add(Text.c("&7重 " + Text.num((long) f.min()) + "~" + Text.num((long) f.max()) + " 斤"));
        }
        lore.add(Text.c(""));
        lore.add(Text.c(n == 0 ? "&8还没收到过" : "&f收到过 &a" + n + " &f个" + (f.king() ? "，最重 &e" + y.getDouble(at(id, f) + "max") + " 斤" : "")));
        String rec = "record." + c.id() + ".";
        if (f.king() && y.getDouble(rec + "jin") > 0) {
            lore.add(Text.c("&f全服最重 &e" + y.getDouble(rec + "jin") + " 斤 &7" + y.getString(rec + "name")));
        }
        ItemStack it = Text.icon(n > 0 ? c.icon() : Material.GRAY_DYE, Text.c((n > 0 ? f.king() ? "&6&l" : "&b" : "&7") + f.name()), lore, n > 0);
        return n > 0 ? it : pw.mc1800.sg.look.Look.mark(it, "锁");
    }

    /** 管理指令和测试用：照正常收到算。编号写错返回 false。 */
    boolean force(Player p, String find) {
        for (Crop c : crops.values()) {
            for (Find f : c.finds()) {
                if (f.id().equals(find)) {
                    found(p, c, f, f.king() ? f.roll(ThreadLocalRandom.current()) : 0);
                    return true;
                }
            }
        }
        return false;
    }
}
