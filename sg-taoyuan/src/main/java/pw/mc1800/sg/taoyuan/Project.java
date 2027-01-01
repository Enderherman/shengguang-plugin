package pw.mc1800.sg.taoyuan;

import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import org.bukkit.Bukkit;
import org.bukkit.Color;
import org.bukkit.FireworkEffect;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.OfflinePlayer;
import org.bukkit.Sound;
import org.bukkit.World;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Firework;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.FireworkMeta;

import java.io.IOException;
import java.time.Instant;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.logging.Level;

/** 共建：当前这一期的五个收集包、进度、完工和发奖。 */
final class Project {

    private static final long DAY = 86_400_000L;

    private final TaoyuanPlugin plugin;
    private final YamlConfiguration state;
    private final Map<String, Pack> packs = new LinkedHashMap<>();
    private String phase = "";
    /** 已经盖好的截数，0 = 只有工地。 */
    private int built;
    private boolean laid;

    Project(TaoyuanPlugin plugin, YamlConfiguration state) {
        this.plugin = plugin;
        this.state = state;
        load();
        countOld();
    }

    private ConfigurationSection cfg() {
        return plugin.getConfig().getConfigurationSection("phases." + phase);
    }

    void load() {
        packs.clear();
        phase = state.getString("current", plugin.getConfig().getString("current-phase", ""));
        stamp();
        ConfigurationSection c = cfg();
        if (c == null) {
            return;
        }
        String at = "phase." + phase + ".";
        built = state.getInt(at + "built", 0);
        laid = state.getBoolean(at + "laid", false);
        ConfigurationSection ps = c.getConfigurationSection("packs");
        for (String id : ps.getKeys(false)) {
            Map<String, Integer> need = new LinkedHashMap<>();
            need(phase, id).forEach((item, n) -> {
                if (!item.contains(":") && Material.getMaterial(item) == null) {
                    plugin.getLogger().warning("收集包 " + id + " 里没有这种物品：" + item);
                } else {
                    need.put(item, n);
                }
            });
            Pack p = new Pack(id, ps.getString(id + ".name", id), ps.getString(id + ".icon", "CHEST"), need);
            ConfigurationSection h = state.getConfigurationSection(at + "packs." + id + ".have");
            if (h != null) {
                h.getKeys(false).forEach(k -> p.have.put(k, h.getInt(k)));
            }
            ConfigurationSection cr = state.getConfigurationSection(at + "packs." + id + ".credit");
            if (cr != null) {
                cr.getKeys(false).forEach(k -> p.credit.put(UUID.fromString(k), cr.getDouble(k)));
            }
            fixCredit(p, ps.getConfigurationSection(id + ".credit-fix"));
            packs.put(id, p);
        }
    }

    /** 中途把要的数量调低后，把以前按旧数量记的出力补上：credit-fix 里写 玩家 UUID: 加多少，只加一次，交满了的不动。 */
    private void fixCredit(Pack p, ConfigurationSection fix) {
        String done = "phase." + phase + ".packs." + p.id + ".credit-fixed";
        if (fix == null || p.done() || state.getBoolean(done)) {
            return;
        }
        fix.getKeys(false).forEach(k -> p.credit.merge(UUID.fromString(k), fix.getDouble(k), Double::sum));
        state.set(done, true);
        save(p);
        plugin.getLogger().info("「" + p.name + "」的出力已按新数量补上：" + p.credit);
    }

    /** 某一期某个包要什么：物品到数量。 */
    private Map<String, Integer> need(String ph, String pack) {
        Map<String, Integer> out = new LinkedHashMap<>();
        for (String s : plugin.getConfig().getStringList("phases." + ph + ".packs." + pack + ".need")) { // 物品 数量
            String[] a = s.trim().split("\\s+");
            out.put(a[0], Integer.parseInt(a[1]));
        }
        return out;
    }

    // ---------- 同类的东西也收 ----------

    private ConfigurationSection group(String item) {
        String g = plugin.getConfig().getString("accept." + item);
        return g == null ? null : plugin.getConfig().getConfigurationSection("groups." + g);
    }

    /** 这一项收哪些东西：先是它自己，再是同组的；open 是这个包里还没交满的几样，它们留着交自己那一项。 */
    private List<String> kinds(String item, Set<String> open) {
        List<String> out = new ArrayList<>(List.of(item));
        ConfigurationSection g = group(item);
        for (String k : g == null ? List.<String>of() : g.getStringList("items")) {
            if (!out.contains(k) && !open.contains(k) && (k.contains(":") || Material.getMaterial(k) != null)) {
                out.add(k);
            }
        }
        return out;
    }

    private Component label(String item) {
        ConfigurationSection g = group(item);
        if (g == null) {
            return plugin.items().label(item);
        }
        return g.contains("name") ? Text.c("&f" + g.getString("name")) : Component.empty().append(plugin.items().label(item)).append(Text.c("&7（或同类）"));
    }

    private int count(Player p, String item, Set<String> open) {
        return kinds(item, open).stream().mapToInt(k -> plugin.items().count(p, k)).sum();
    }

    private int take(Player p, String item, Set<String> open, int amount) {
        int left = amount;
        for (String k : kinds(item, open)) {
            if (left > 0) {
                left -= plugin.items().take(p, k, left);
            }
        }
        return amount - left;
    }

    /** 收哪几种，写在材料下面。 */
    private void kindsLore(String item, List<Component> lore) {
        ConfigurationSection g = group(item);
        if (g != null) {
            g.getStringList("text").forEach(t -> lore.add(Text.c("&7   " + t)));
        }
    }

    // ---------- 自己交够一份，才能用那座楼 ----------

    /** 加盖的房子不用交材料，跟着它前面那一期算。 */
    String base(String id) {
        return plugin.getConfig().getString("extras." + id + ".after", id);
    }

    double minShare() {
        return plugin.getConfig().getDouble("enjoy.min-share", 0.05);
    }

    private List<String> packIds(String ph) {
        ConfigurationSection c = plugin.getConfig().getConfigurationSection("phases." + ph + ".packs");
        return c == null ? List.of() : List.copyOf(c.getKeys(false));
    }

    /** 这个人给整座楼交了几成：每个包分量一样，盖好以后补交的也算。 */
    double share(String id, UUID who) {
        String ph = base(id);
        List<String> ids = packIds(ph);
        double sum = 0;
        for (String p : ids) {
            sum += state.getDouble("phase." + ph + ".packs." + p + ".credit." + who);
        }
        return (ids.isEmpty() ? 0 : sum / ids.size()) + state.getDouble("phase." + ph + ".makeup." + who);
    }

    /** 加盖的房子写了 free: true，就谁都能用，不看交了多少。 */
    boolean enough(String id, UUID who) {
        return plugin.getConfig().getBoolean("extras." + id + ".free", false) || share(id, who) >= minShare() - 1e-9;
    }

    /** 楼盖好了，而且这个人交够了。 */
    boolean enjoys(String id, Player p) {
        return opened(id) && enough(id, p.getUniqueId());
    }

    /** 还差的那一份，只交这一种东西要几个。 */
    private int lack(String ph, UUID who, String pack, String item) {
        double left = minShare() - share(ph, who);
        Map<String, Integer> need = need(ph, pack);
        return left <= 1e-9 ? 0 : (int) Math.ceil(left * packIds(ph).size() * need.size() * need.get(item) - 1e-6);
    }

    /** 每个人这一样要交多少：总数的 5%，不满一个算一个。 */
    private int quota(String ph, String pack, String item) {
        return (int) Math.ceil(need(ph, pack).get(item) * minShare() - 1e-6);
    }

    /** 这个人这一样交过多少，盖的时候交的和盖好后补的都算。 */
    private int given(String ph, UUID who, String pack, String item) {
        return state.getInt("phase." + ph + ".given." + who + "." + pack + "." + item);
    }

    private void give(String ph, UUID who, String pack, String item, int n) {
        state.set("phase." + ph + ".given." + who + "." + pack + "." + item, given(ph, who, pack, item) + n);
    }

    /** 1.7.0 以前只记了出力、没记每样交了几个，第一次启动时按出力折算一遍，出力本身不动。 */
    void countOld() {
        for (String ph : plugin.getConfig().getStringList("phase-order")) {
            String at = "phase." + ph + ".";
            if (state.getBoolean(at + "given-counted") || !state.contains(at + "laid")) {
                continue;
            }
            List<String> ids = packIds(ph);
            for (String pack : ids) {
                Map<String, Integer> need = need(ph, pack);
                Map<String, Integer> pool = new LinkedHashMap<>();
                need.keySet().forEach(k -> pool.put(k, state.getInt(at + "packs." + pack + ".have." + k)));
                ConfigurationSection cr = state.getConfigurationSection(at + "packs." + pack + ".credit");
                for (String who : cr == null ? List.<String>of() : cr.getKeys(false)) {
                    double left = cr.getDouble(who) * need.size();
                    for (var e : need.entrySet()) {
                        int n = (int) Math.min(pool.get(e.getKey()), Math.round(left * e.getValue()));
                        if (n > 0) {
                            give(ph, UUID.fromString(who), pack, e.getKey(), n);
                            pool.merge(e.getKey(), -n, Integer::sum);
                            left -= n / (double) e.getValue();
                        }
                    }
                }
            }
            ConfigurationSection mk = state.getConfigurationSection(at + "makeup");
            for (String who : mk == null ? List.<String>of() : mk.getKeys(false)) {
                double left = mk.getDouble(who) * ids.size();
                UUID id = UUID.fromString(who);
                for (String pack : ids) {
                    Map<String, Integer> need = need(ph, pack);
                    for (var e : need.entrySet()) {
                        int n = (int) Math.min(quota(ph, pack, e.getKey()) - given(ph, id, pack, e.getKey()), Math.round(left * need.size() * e.getValue()));
                        if (n > 0) {
                            give(ph, id, pack, e.getKey(), n);
                            left -= n / (double) e.getValue() / need.size();
                        }
                    }
                }
            }
            state.set(at + "given-counted", true);
            plugin.dirty();
        }
    }

    /** 包交满以后补自己的那一份，只收到够为止；不推进度，也不分奖励。 */
    void makeup(Player p, String id, String pack) {
        String ph = base(id);
        UUID who = p.getUniqueId();
        if (enough(ph, who)) {
            p.sendMessage(Text.c("&6[共建] &a你已经交够了，不用再补。"));
            return;
        }
        Map<String, Integer> need = need(ph, pack);
        List<Component> gave = new ArrayList<>();
        for (var e : need.entrySet()) {
            int want = Math.min(Math.min(lack(ph, who, pack, e.getKey()), quota(ph, pack, e.getKey()) - given(ph, who, pack, e.getKey())), count(p, e.getKey(), Set.of()));
            int got = want <= 0 ? 0 : take(p, e.getKey(), Set.of(), want);
            if (got > 0) {
                String at = "phase." + ph + ".makeup." + who;
                state.set(at, state.getDouble(at) + got / (double) e.getValue() / need.size() / packIds(ph).size());
                give(ph, who, pack, e.getKey(), got);
                gave.add(Text.c("&f").append(label(e.getKey())).append(Text.c(" &e×" + Text.num(got))));
            }
        }
        if (!enough(ph, who) && packIds(ph).stream().allMatch(k -> need(ph, k).keySet().stream().allMatch(m -> given(ph, who, k, m) >= quota(ph, k, m)))) {
            String at = "phase." + ph + ".makeup." + who; // 每样都交满了，折算旧数时的零头补齐
            state.set(at, state.getDouble(at) + minShare() - share(ph, who));
        }
        if (gave.isEmpty() && !enough(ph, who) && need.keySet().stream().allMatch(k -> given(ph, who, pack, k) >= quota(ph, pack, k))) {
            p.sendMessage(Text.c("&6[共建] &a这个包你已经交够了，去交别的包吧。"));
            return;
        }
        if (gave.isEmpty()) {
            p.sendMessage(Text.c("&6[共建] &c背包里没有这个包要的东西。&7改过名、附过魔的不收。"));
            p.playSound(p.getLocation(), Sound.BLOCK_NOTE_BLOCK_BASS, 1f, 0.8f);
            return;
        }
        plugin.saveNow(); // 东西已经收走，马上落盘
        Component line = Text.c("&6[共建] &f补交了 ");
        for (int i = 0; i < gave.size(); i++) {
            line = line.append(i == 0 ? Component.empty() : Text.c("&7、")).append(gave.get(i));
        }
        p.sendMessage(line.append(Text.c("&f。" + (enough(ph, who) ? "" : mine(ph, who)))));
        p.playSound(p.getLocation(), Sound.ENTITY_EXPERIENCE_ORB_PICKUP, 0.8f, 1.2f);
        reached(p, ph, false);
    }

    /** 刚好交够时说一声。 */
    private void reached(Player p, String ph, boolean before) {
        if (!before && enough(ph, p.getUniqueId())) {
            p.sendMessage(Text.c("&6[共建] &a你给「" + phaseName(ph) + "」交够了！" + (opened(ph) ? "现在就能用。" : "盖好就能用。")));
        }
    }

    /** 自己交了多少，写在菜单和提示里。 */
    String mine(String id, UUID who) {
        return "&f你给整座楼交了 &e" + percent(share(id, who)) + (enough(id, who) ? "&f，&a已经够用" : "&f，满 &e" + percent(minShare()) + " &f才能用");
    }

    /** 补交界面里的一个包。 */
    ItemStack makeupIcon(Player viewer, String id, String pack) {
        String ph = base(id);
        UUID who = viewer.getUniqueId();
        List<Component> lore = new ArrayList<>(List.of(Text.c("&f你自己要交的：")));
        boolean all = true;
        for (String item : need(ph, pack).keySet()) {
            int want = quota(ph, pack, item);
            int mine = Math.min(want, given(ph, who, pack, item));
            boolean ok = mine >= want;
            all &= ok;
            lore.add(Text.c(ok ? "&a✔ " : "&7· ").append(label(item)).append(Text.c(" &e" + Text.num(mine) + "&7/" + Text.num(want)
                    + (ok ? "" : "  背包里有 " + Text.num(count(viewer, item, Set.of()))))));
            kindsLore(item, lore);
        }
        lore.add(Text.c(""));
        lore.add(Text.c(all ? "&a这个包你交够了" : "&a点击，把背包里对得上的交进去，够了就停"));
        String at = "phases." + ph + ".packs." + pack;
        return Text.icon(Material.valueOf(plugin.getConfig().getString(at + ".icon", "CHEST")), Text.c("&6" + plugin.getConfig().getString(at + ".name", pack)), lore, all);
    }

    List<String> makeupPacks(String id) {
        return packIds(base(id));
    }

    /** 开工和完工的时间。1.1.0 以前没记，第一次读到时补成现在。 */
    private void stamp() {
        String at = "phase." + phase + ".";
        if (state.getBoolean(at + "laid") && !state.contains(at + "started")) {
            state.set(at + "started", System.currentTimeMillis());
            plugin.dirty();
        }
        if (state.getBoolean(at + "finished") && !state.contains(at + "finished-at")) {
            state.set(at + "finished-at", System.currentTimeMillis());
            plugin.dirty();
        }
    }

    // ---------- 下一期和不用交材料的加盖 ----------

    /** 排在这一期后面的是哪期，没有了返回 null。 */
    private String next() {
        List<String> order = plugin.getConfig().getStringList("phase-order");
        int i = order.indexOf(phase);
        return i < 0 || i + 1 >= order.size() ? null : order.get(i + 1);
    }

    /** 前一座盖好以后，这座楼还要等多久；phase-gap.enabled 关着就不等。 */
    private long gap(String id) {
        ConfigurationSection g = plugin.getConfig().getConfigurationSection("phase-gap");
        return g == null || !g.getBoolean("enabled", false) ? 0 : Math.max(0, Math.round(g.getDouble("days." + id, 0) * DAY));
    }

    /** 这座楼最早什么时候开工，after 是它前面那座，要已经盖好。 */
    private long dueAt(String id, String after) {
        return state.getLong("phase." + after + ".finished-at") + gap(id);
    }

    private static String days(long ms) {
        return Math.ceilDiv(ms, DAY) + " 天";
    }

    /** 每分钟看一次：到时候了就开下一期，或者把加盖的房子盖起来。 */
    void schedule() throws IOException {
        World w = plugin.world();
        if (w == null || plugin.builder().busy()) {
            return;
        }
        ConfigurationSection ex = plugin.getConfig().getConfigurationSection("extras");
        for (String id : ex == null ? List.<String>of() : ex.getKeys(false)) {
            if (!opened(id) && extraDue(id, ex.getConfigurationSection(id))) {
                Runnable after = () -> {
                    state.set("extra." + id + ".done", true);
                    plugin.saveNow();
                    ex.getStringList(id + ".say").forEach(this::say);
                };
                if (!plugin.builder().build(id, 1, w, after)) {
                    after.run();
                }
                return;
            }
        }
        String next = next();
        if (finished() && next != null && System.currentTimeMillis() >= dueAt(next, phase)) {
            state.set("current", next);
            load();
            start();
        }
    }

    private boolean extraDue(String id, ConfigurationSection s) {
        String after = s.getString("after", "");
        return finished(after) && System.currentTimeMillis() >= dueAt(id, after);
    }

    /** 一座楼（共建的或加盖的）盖好没有，盖好就能用里面的玩法。 */
    boolean opened(String id) {
        return finished(id) || state.getBoolean("extra." + id + ".done", false);
    }

    /** 一座还没盖好的楼现在到哪一步了，写在共建菜单的按钮上。 */
    List<String> waiting(String id) {
        ConfigurationSection ex = plugin.getConfig().getConfigurationSection("extras." + id);
        if (ex != null) {
            String after = ex.getString("after", "");
            long wait = gap(id);
            String when = !finished(after) ? "&7「" + phaseName(after) + "」盖好" + (wait > 0 ? "后再过 " + days(wait) : "以后") + "自动盖好"
                    : System.currentTimeMillis() >= dueAt(id, after) ? "&e马上就盖好" : "&e" + date(dueAt(id, after)) + "自动盖好";
            return List.of(when, "&7不用交材料");
        }
        if (id.equals(phase)) {
            return laid ? List.of("&a正在盖 " + Text.bar(progress()) + " &e" + (int) (progress() * 100) + "%", "&f材料在下面一行交")
                    : List.of("&e马上开工");
        }
        List<String> order = plugin.getConfig().getStringList("phase-order");
        int i = order.indexOf(id);
        List<String> out = new ArrayList<>(List.of("&7还没开工"));
        if (id.equals(next()) && laid) {
            long wait = gap(id);
            if (!finished()) {
                out.add("&7「" + name() + "」盖好" + (wait > 0 ? "后再过 " + days(wait) + "开工" : "后马上开工"));
            } else {
                out.add(System.currentTimeMillis() >= dueAt(id, phase) ? "&e马上开工" : "&e" + date(dueAt(id, phase)) + "开工");
            }
        } else if (i > 0) {
            out.add("&7排在「" + phaseName(order.get(i - 1)) + "」后面");
        }
        return out;
    }

    String phaseName(String id) {
        return plugin.getConfig().getString("phases." + id + ".name", id);
    }

    private static String date(long at) {
        return DateTimeFormatter.ofPattern("M 月 d 日").format(Instant.ofEpochMilli(at).atZone(Season.ZONE));
    }

    /** 已经动工的各期，按先后。 */
    List<String> begun() {
        List<String> out = new ArrayList<>(plugin.getConfig().getStringList("phase-order"));
        out.removeIf(p -> !state.getBoolean("phase." + p + ".laid", false));
        return out;
    }

    String phase() {
        return phase;
    }

    Map<String, Pack> packs() {
        return packs;
    }

    boolean open() {
        return cfg() != null && laid;
    }

    boolean finished(String ph) {
        return state.getBoolean("phase." + ph + ".finished", false);
    }

    boolean finished() {
        return finished(phase);
    }

    /** 某一期盖好了几截。 */
    int built(String ph) {
        return state.getBoolean("extra." + ph + ".done", false) ? 1 : state.getInt("phase." + ph + ".built", 0);
    }

    String name() {
        ConfigurationSection c = cfg();
        return c == null ? "" : c.getString("name", phase);
    }

    double progress() {
        return packs.values().stream().mapToDouble(Pack::progress).average().orElse(0);
    }

    double xpBonus() {
        return state.getLong("xp-until", 0) > System.currentTimeMillis() ? plugin.getConfig().getDouble("reward.server-xp", 0.5) : 0;
    }

    /** 这个人现在有没有完工的技能经验加成：要给带来加成的那座楼交够。以前没记是哪座的，大家都有。 */
    double xpBonus(Player p) {
        double b = xpBonus();
        String from = state.getString("xp-from");
        return b > 0 && (from == null || enough(from, p.getUniqueId())) ? b : 0;
    }

    /** 技能经验加成再加几小时，from 是哪座楼带来的。 */
    void addXp(int hours, String from) {
        state.set("xp-from", from);
        state.set("xp-until", Math.max(System.currentTimeMillis(), xpUntil()) + hours * 3_600_000L);
        plugin.dirty();
    }

    long xpUntil() {
        return state.getLong("xp-until", 0);
    }

    private void save(Pack p) {
        String at = "phase." + phase + ".packs." + p.id + ".";
        p.have.forEach((k, v) -> state.set(at + "have." + k, v));
        p.credit.forEach((k, v) -> state.set(at + "credit." + k, v));
        plugin.dirty();
    }

    /** 开工：先铺工地（第 0 截）。 */
    void start() throws IOException {
        World w = plugin.world();
        if (cfg() == null || w == null || laid) {
            return;
        }
        Runnable after = () -> {
            laid = true;
            state.set("phase." + phase + ".laid", true);
            state.set("phase." + phase + ".started", System.currentTimeMillis());
            plugin.saveNow();
            say("&6[共建] &e" + name() + " &f开工了！挖矿、种田、钓鱼、打塔的材料都用得上，输入 &a/gongjian &f看看缺什么。");
        };
        if (!plugin.builder().build(phase, 0, w, after)) {
            after.run();
        }
    }

    /** 把背包里这个包要的东西都交上，返回要告诉玩家的话。 */
    void donate(Player p, Pack pack) {
        if (open() && pack.done() && !enough(phase, p.getUniqueId())) {
            makeup(p, phase, pack.id);
            return;
        }
        if (!open() || pack.done()) {
            p.sendMessage(Text.c("&6[共建] &7这个包已经交满了，看看别的吧。"));
            return;
        }
        boolean before = enough(phase, p.getUniqueId());
        List<Component> gave = new ArrayList<>();
        for (String item : pack.need.keySet()) {
            int want = Math.min(pack.left(item), count(p, item, pack.open()));
            int got = want <= 0 ? 0 : take(p, item, pack.open(), want);
            if (got > 0) {
                pack.add(p.getUniqueId(), item, got);
                give(phase, p.getUniqueId(), pack.id, item, got);
                gave.add(Text.c("&f").append(label(item)).append(Text.c(" &e×" + Text.num(got))));
            }
        }
        if (gave.isEmpty()) {
            p.sendMessage(Text.c("&6[共建] &c背包里没有「" + pack.name + "&c」要的东西。&7改过名、附过魔的不收。"));
            p.playSound(p.getLocation(), Sound.BLOCK_NOTE_BLOCK_BASS, 1f, 0.8f);
            return;
        }
        save(pack);
        plugin.saveNow(); // 东西已经收走，马上落盘
        Component line = Text.c("&6[共建] &f交了 ");
        for (int i = 0; i < gave.size(); i++) {
            line = line.append(i == 0 ? Component.empty() : Text.c("&7、")).append(gave.get(i));
        }
        p.sendMessage(line.append(Text.c("&f，你在「" + pack.name + "&f」出力 &a" + percent(pack.credit.get(p.getUniqueId())) + "&f。")));
        p.playSound(p.getLocation(), Sound.ENTITY_EXPERIENCE_ORB_PICKUP, 0.8f, 1.2f);
        reached(p, phase, before);
        if (pack.done()) {
            packDone(pack);
        }
    }

    static String percent(double v) {
        double n = v * 100;
        return n > 0 && n < 0.1 ? "不到 0.1%" : String.format("%.1f%%", Math.floor(n * 10 + 1e-6) / 10).replace(".0%", "%");
    }

    private void packDone(Pack pack) {
        ConfigurationSection r = plugin.getConfig().getConfigurationSection("reward");
        double cap = r.getDouble("share-cap", 0.4);
        UUID top = pack.top();
        for (UUID id : pack.credit.keySet()) {
            double share = pack.share(id, cap);
            long money = Math.round(r.getLong("pack-money", 20000) * share / 10) * 10;
            int tickets = (int) Math.floor(r.getInt("pack-tickets", 20) * share + 0.5);
            OfflinePlayer op = Bukkit.getOfflinePlayer(id);
            if (money > 0) {
                plugin.deposit(op, money);
            }
            if (tickets > 0) {
                plugin.reward(id, r.getString("ticket-command", "").replace("{n}", "" + tickets));
            }
            if (id.equals(top)) {
                plugin.reward(id, r.getString("top-command", ""));
                state.set("phase." + phase + ".packs." + pack.id + ".top", op.getName() == null ? "?" : op.getName());
            }
            Player p = op.getPlayer();
            if (p != null) {
                p.sendMessage(Text.c("&6[共建] &f「" + pack.name + "&f」交满了，你出力 " + percent(pack.credit.get(id)) + "，得到 &6" + Text.num(money) + " 金币"
                        + (tickets > 0 ? "&f和 &b" + tickets + " 张小号技能经验券" : "") + (id.equals(top) ? "&f，还有出力第一的 &d自选宝石袋" : "") + "&f。"));
            }
        }
        say("&6[共建] &f「" + pack.name + "&f」交满了！出力最多的是 &e" + topName(pack) + "&f，房子又盖高了一截。");
        plugin.saveNow();
        advance();
    }

    String topName(Pack pack) {
        String saved = state.getString("phase." + phase + ".packs." + pack.id + ".top");
        if (saved != null) {
            return saved;
        }
        UUID top = pack.top();
        String n = top == null ? null : Bukkit.getOfflinePlayer(top).getName();
        return n == null ? "还没有人" : n;
    }

    /** 交满几个包就盖到第几截；中途重启的也从这里接上。 */
    void advance() {
        World w = plugin.world();
        if (!open() || w == null || plugin.builder().busy()) {
            return;
        }
        int target = (int) packs.values().stream().filter(Pack::done).count();
        if (built < target) {
            int next = built + 1;
            Runnable after = () -> {
                built = next;
                state.set("phase." + phase + ".built", built);
                plugin.saveNow();
                advance();
            };
            try {
                if (!plugin.builder().build(phase, next, w, after)) {
                    after.run();
                }
            } catch (IOException | RuntimeException e) {
                plugin.getLogger().log(Level.SEVERE, "第 " + next + " 截盖不起来", e);
            }
        } else if (target == packs.size() && !finished()) {
            finish();
        }
    }

    private void finish() {
        state.set("phase." + phase + ".finished", true);
        state.set("phase." + phase + ".finished-at", System.currentTimeMillis());
        ConfigurationSection r = plugin.getConfig().getConfigurationSection("reward");
        addXp(r.getInt("server-xp-hours", 72), phase);
        Set<UUID> all = new LinkedHashSet<>();
        for (Pack p : packs.values()) {
            p.credit.forEach((id, c) -> {
                if (c >= r.getDouble("finish-min-share", 0.05) - 1e-9) {
                    all.add(id);
                }
            });
        }
        for (UUID id : all) {
            for (String cmd : r.getStringList("finish-commands")) {
                plugin.reward(id, cmd);
            }
        }
        plugin.saveNow();
        say("&6&l[共建] &e" + name() + " &f盖好了！任意一个包里出力满 5% 的人，宝石已经发到背包。");
        say("&6[共建] &f给整座楼交满 &e" + percent(minShare()) + " &f的人，现在就能用它，还有&a三天技能经验 +50%&f。没交够的随时去 &a/gongjian &f补交，补够就有。");
        ConfigurationSection c = cfg();
        for (String s : c.getStringList("finish-say")) {
            say(s);
        }
        fireworks();
    }

    private void fireworks() {
        Location l = plugin.point(phase, "display");
        if (l == null) {
            return;
        }
        for (int i = 0; i < 8; i++) {
            Bukkit.getScheduler().runTaskLater(plugin, () -> {
                Location at = l.clone().add(Math.random() * 16 - 8, 6, Math.random() * 16 - 8);
                at.getWorld().spawn(at, Firework.class, f -> {
                    FireworkMeta m = f.getFireworkMeta();
                    m.setPower(1);
                    m.addEffect(FireworkEffect.builder().with(FireworkEffect.Type.BALL_LARGE).withColor(Color.fromRGB(0xFFB7D5), Color.YELLOW).withFlicker().build());
                    f.setFireworkMeta(m);
                });
            }, 20L + i * 15L);
        }
        for (Player p : Bukkit.getOnlinePlayers()) {
            p.playSound(p.getLocation(), Sound.UI_TOAST_CHALLENGE_COMPLETE, 0.7f, 1f);
        }
    }

    private void say(String s) {
        Bukkit.broadcast(Text.c(s));
    }

    // ---------- 牌子和界面 ----------

    /** 盖好的那几期，牌子上留着出力第一的名字。 */
    Component board(String ph) {
        if (ph.equals(phase)) {
            return board();
        }
        ConfigurationSection c = plugin.getConfig().getConfigurationSection("phases." + ph);
        StringBuilder s = new StringBuilder("&6&l" + c.getString("name", ph) + " &a是大家一起盖的");
        for (String id : c.getConfigurationSection("packs").getKeys(false)) {
            s.append("\n&7").append(c.getString("packs." + id + ".name", id)).append(" &7出力第一 &e")
                    .append(state.getString("phase." + ph + ".packs." + id + ".top", "没留名"));
        }
        return Text.c(s.toString());
    }

    /** 工地牌子上的字。 */
    private Component board() {
        StringBuilder s = new StringBuilder("&6&l共建 · " + name());
        if (finished()) {
            s.append("\n&a已经盖好了，").append(unlock());
            for (Pack p : packs.values()) {
                s.append("\n&7").append(p.name).append(" &7出力第一 &e").append(topName(p));
            }
            if (next() != null) {
                s.append("\n&f下一座 &e").append(plugin.getConfig().getString("phases." + next() + ".name")).append(" &f").append(when());
            }
        } else {
            for (Pack p : packs.values()) {
                s.append("\n&f").append(p.name).append(" ").append(p.done() ? "&a已交满" : Text.bar(p.progress()) + " &e" + (int) (p.progress() * 100) + "%");
            }
            s.append("\n&f每交满一个包，房子就盖高一截");
            s.append("\n&f全部交满就开张，").append(unlock());
            s.append("\n&a右键旁边的工头交材料");
        }
        return Text.c(s.toString());
    }

    private String when() {
        long left = dueAt(next(), phase) - System.currentTimeMillis();
        return left <= 0 ? "马上开工" : "&f" + days(left) + "后开工";
    }

    /** 盖好有什么用。旧 config.yml 里没有这一项时用插件自带的。 */
    private String unlock() {
        String u = plugin.getConfig().getString("phases." + phase + ".unlock");
        return u == null ? "盖好就有新玩法" : u;
    }

    /** 进服时说一句：盖到哪了、还缺什么、去哪交；盖好了就说能干什么。点一下直接打开。 */
    Component hint(boolean kitchen, Player p) {
        String want = plugin.getConfig().getString("kitchen.need-phase", "shisi");
        if (kitchen && !enough(want, p.getUniqueId()) && (!open() || finished())) {
            return Text.c("&6[桃源] &f" + phaseName(want) + "开着门。" + mine(want, p.getUniqueId()) + "&f。&a&n点这里补交").clickEvent(ClickEvent.runCommand("/chufang"));
        }
        if (!open() || finished()) {
            String next = open() && finished() && next() != null ? "下一座" + plugin.getConfig().getString("phases." + next() + ".name") + when() + "&f。" : "";
            return Text.c("&6[桃源] &f" + (kitchen ? "食肆开着门，" + (opened("jiufang") ? "做菜、酿酒都行" : "亲手收庄稼掉的优质作物可以做菜") + "，今天的订单也能交。" : "") + next + "&a&n点这里进食肆")
                    .clickEvent(ClickEvent.runCommand("/chufang"));
        }
        List<String> left = packs.values().stream().filter(x -> !x.done()).map(x -> x.name + " &e" + (int) (x.progress() * 100) + "%&f").toList();
        return Text.c("&6[共建] &f" + plugin.getConfig().getString("phases." + phase + ".where", "主城南门旁") + "正在盖 &e" + name() + "&f，" + unlock() + "。还没交满的：" + String.join("、", left) + "。" + mine(phase, p.getUniqueId()) + "&f。&a&n点这里交材料")
                .clickEvent(ClickEvent.runCommand("/gongjian"));
    }

    ItemStack icon(Player viewer, Pack p) {
        List<Component> lore = new ArrayList<>();
        boolean lack = !enough(phase, viewer.getUniqueId());
        for (var e : p.need.entrySet()) {
            int have = p.have.getOrDefault(e.getKey(), 0);
            lore.add(Text.c(have >= e.getValue() ? "&a✔ " : "&7· ").append(label(e.getKey()))
                    .append(Text.c(" &e" + Text.num(have) + "&7/" + Text.num(e.getValue()))));
            kindsLore(e.getKey(), lore);
            int mine = p.done() ? 0 : Math.min(p.left(e.getKey()), count(viewer, e.getKey(), p.open()));
            if (mine > 0) {
                lore.add(Text.c("&a   背包里有 " + Text.num(mine) + " 个可以交"));
            }
            if (lack) {
                int want = quota(phase, p.id, e.getKey());
                lore.add(Text.c("&7   你自己交了 &e" + Text.num(Math.min(want, given(phase, viewer.getUniqueId(), p.id, e.getKey()))) + "&7/" + Text.num(want)));
            }
        }
        lore.add(Text.c(""));
        lore.add(Text.c(Text.bar(p.progress()) + " &e" + (int) (p.progress() * 100) + "%"));
        lore.add(Text.c("&7你在这个包的出力：&f" + percent(p.credit.getOrDefault(viewer.getUniqueId(), 0.0))));
        List<Map.Entry<UUID, Double>> rank = p.credit.entrySet().stream()
                .sorted(Comparator.comparingDouble((Map.Entry<UUID, Double> x) -> x.getValue()).reversed()).limit(3).toList();
        for (int i = 0; i < rank.size(); i++) {
            String n = Bukkit.getOfflinePlayer(rank.get(i).getKey()).getName();
            lore.add(Text.c("&7第 " + (i + 1) + " 名 &e" + n + " &7" + percent(rank.get(i).getValue())));
        }
        lore.add(Text.c(""));
        lore.add(Text.c(p.done() ? lack ? "&a已经交满了，点击补交你自己的那份" : "&a已经交满了" : "&a点击，把背包里对得上的都交进去"));
        return Text.icon(Material.valueOf(p.icon), Text.c("&6" + p.name), lore, p.done());
    }
}
