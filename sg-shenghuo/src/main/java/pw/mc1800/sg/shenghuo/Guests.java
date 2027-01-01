package pw.mc1800.sg.shenghuo;

import com.destroystokyo.paper.profile.PlayerProfile;
import com.destroystokyo.paper.profile.ProfileProperty;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Particle;
import org.bukkit.Registry;
import org.bukkit.Sound;
import org.bukkit.block.Block;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.entity.Villager;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.CreatureSpawnEvent;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.SkullMeta;

import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;

/**
 * 桃源来客：客人到玩家自己的领地、地皮做客，讨一样东西；给了就涨交情。
 * 客人只在玩家上线时来，没招待的会一直等，攒满就先不来新的。
 */
final class Guests implements Listener {

    record Ask(String group, int amount) {
    }

    record Gift(String text, List<String> commands, List<String> items) {
    }

    record Guest(String id, String name, Villager.Profession job, Villager.Type type, Material icon, String about, List<Ask> asks, List<String> hello,
                 List<String> thanks, List<String> letters, List<Gift> gifts, String house) {
    }

    private final ShenghuoPlugin plugin;
    private final Map<String, Guest> guests = new LinkedHashMap<>();
    /** 玩家 → 现在站在他家里的客人 */
    private final Map<UUID, Villager> here = new HashMap<>();
    private final Map<UUID, Integer> athome = new HashMap<>();
    private final Map<UUID, Integer> online = new HashMap<>();
    /** 交情满了搬进主城的常客 */
    private final Map<String, Villager> settled = new HashMap<>();
    private List<Integer> hearts = List.of();
    private boolean spawning;

    Guests(ShenghuoPlugin plugin) {
        this.plugin = plugin;
    }

    int size() {
        return guests.size();
    }

    void load() {
        clear();
        guests.clear();
        hearts = plugin.getConfig().getIntegerList("guests.hearts");
        ConfigurationSection all = plugin.getConfig().getConfigurationSection("guests.list");
        for (String id : all == null ? List.<String>of() : List.copyOf(all.getKeys(false))) {
            ConfigurationSection s = all.getConfigurationSection(id);
            try {
                List<Ask> asks = new ArrayList<>();
                for (String a : s.getStringList("asks")) {
                    String[] x = a.trim().split("\\s+");
                    if (plugin.group(x[0]) == null) {
                        plugin.getLogger().warning("客人 " + id + " 要的 " + x[0] + " 没写在 groups 里");
                        continue;
                    }
                    asks.add(new Ask(x[0], Integer.parseInt(x[1])));
                }
                List<Gift> gifts = new ArrayList<>();
                for (Map<?, ?> m : s.getMapList("gifts")) {
                    gifts.add(new Gift(String.valueOf(m.get("text")), strings(m.get("commands")), strings(m.get("items"))));
                }
                if (asks.isEmpty() || s.getStringList("letters").size() < hearts.size() || gifts.size() < hearts.size()) {
                    throw new IllegalArgumentException("要的东西、来信或礼物没写够");
                }
                guests.put(id, new Guest(id, s.getString("name", id), Registry.VILLAGER_PROFESSION.getOrThrow(NamespacedKey.minecraft(s.getString("job", "farmer"))),
                        Registry.VILLAGER_TYPE.getOrThrow(NamespacedKey.minecraft(s.getString("type", "plains"))), plugin.material(s.getString("icon")), s.getString("about", ""),
                        asks, s.getStringList("hello"), s.getStringList("thanks"), s.getStringList("letters"), gifts, s.getString("house", "")));
            } catch (RuntimeException e) {
                plugin.getLogger().warning("客人 " + id + " 写错了，先不来：" + e);
            }
        }
    }

    private static List<String> strings(Object o) {
        return o instanceof List<?> l ? l.stream().map(String::valueOf).toList() : List.of();
    }

    void clear() {
        here.values().forEach(Entity::remove);
        here.clear();
        settled.values().forEach(Entity::remove);
        settled.clear();
    }

    void left(UUID id) {
        Villager v = here.remove(id);
        if (v != null) {
            v.remove();
        }
        athome.remove(id);
        online.remove(id);
    }

    private ConfigurationSection data(Player p) {
        return plugin.data(p.getUniqueId(), "guests");
    }

    /** 在等着的客人：「编号 东西 数量」。 */
    private List<String> waiting(Player p) {
        return data(p).getStringList("waiting");
    }

    // ---------- 来和走 ----------

    void second(int tick) {
        for (Player p : Bukkit.getOnlinePlayers()) {
            int on = online.merge(p.getUniqueId(), 1, Integer::sum);
            if (on % 60 == 0) {
                maybeArrive(p);
            }
            boolean home = tick % 2 == 0 ? plugin.land().home(p) : athome.getOrDefault(p.getUniqueId(), 0) > 0;
            int n = home ? athome.merge(p.getUniqueId(), 1, Integer::sum) : 0;
            if (!home) {
                athome.put(p.getUniqueId(), 0);
            }
            stand(p, n);
        }
        if (tick % 5 == 0) {
            keepSettled();
        }
    }

    /** 每天最多来几位，按今天在线的时间一位一位来。 */
    private void maybeArrive(Player p) {
        ConfigurationSection d = data(p);
        String today = LocalDate.now(ZoneId.of("Asia/Shanghai")).toString();
        if (!today.equals(d.getString("day"))) {
            d.set("day", today);
            d.set("came", 0);
            d.set("minutes", 0);
        }
        int min = d.getInt("minutes") + 1;
        d.set("minutes", min);
        plugin.dirty();
        List<Integer> after = plugin.getConfig().getIntegerList("guests.arrive-minutes");
        int came = d.getInt("came");
        if (came < after.size() && min >= after.get(came) && waiting(p).size() < plugin.getConfig().getInt("guests.max-waiting", 5)) {
            arrive(p, null);
            d.set("came", came + 1);
        }
    }

    void arrive(Player p, String who) {
        List<String> now = new ArrayList<>(waiting(p));
        List<Guest> can = guests.values().stream().filter(g -> now.stream().noneMatch(w -> w.startsWith(g.id() + " "))).toList();
        if (can.isEmpty()) {
            return;
        }
        ConfigurationSection d = data(p);
        // 第一位固定是名单里的头一个；以后随便来一位
        Guest g = who != null && guests.containsKey(who) ? guests.get(who) : !d.getBoolean("met") ? can.getFirst() : can.get(ThreadLocalRandom.current().nextInt(can.size()));
        Ask a = !d.getBoolean("met") && who == null ? g.asks().getFirst() : g.asks().get(ThreadLocalRandom.current().nextInt(g.asks().size()));
        now.add(g.id() + " " + a.group() + " " + a.amount());
        d.set("waiting", now);
        d.set("met", true);
        plugin.dirty();
        p.sendMessage(Text.c("&d[来客] " + g.name() + " &f想到你家坐坐。回自己的领地或地皮就能见到，也可以看 &a/laike").clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/laike")));
        p.playSound(p, Sound.ENTITY_VILLAGER_AMBIENT, 0.7f, 1);
    }

    /** 在自己家待了一会儿，头一位客人就站到附近；离家、走远了就收起来。 */
    private void stand(Player p, int seconds) {
        UUID id = p.getUniqueId();
        Villager v = here.get(id);
        List<String> w = waiting(p);
        if (v != null && (!v.isValid() || seconds == 0 || w.isEmpty() || !v.getWorld().equals(p.getWorld()) || v.getLocation().distanceSquared(p.getLocation()) > 1600)) {
            v.remove();
            here.remove(id);
            v = null;
        }
        if (v != null) {
            if (v.getLocation().distanceSquared(p.getLocation()) < 100) {
                v.lookAt(p.getEyeLocation());
            }
            return;
        }
        if (seconds < 8 || seconds % 4 != 0 || w.isEmpty() || p.isFlying() || p.isGliding() || p.isInsideVehicle() || p.isSleeping()) {
            return;
        }
        Guest g = guests.get(w.getFirst().split(" ")[0]);
        Location at = spot(p);
        if (g == null || at == null) {
            return;
        }
        here.put(id, spawn(at, g, g.name()));
        p.sendMessage(Text.c("&d[来客] " + g.name() + "&f：" + pick(g.hello()) + " &7（右键客人）"));
        p.playSound(at, Sound.BLOCK_BELL_USE, 0.5f, 1.4f);
    }

    /** 玩家旁边 2 到 4 格、脚下踏实、站得下人的地方。 */
    private static Location spot(Player p) {
        ThreadLocalRandom r = ThreadLocalRandom.current();
        for (int i = 0; i < 24; i++) {
            int dx = r.nextInt(-4, 5);
            int dz = r.nextInt(-4, 5);
            if (Math.max(Math.abs(dx), Math.abs(dz)) < 2) {
                continue;
            }
            for (int dy = 1; dy >= -2; dy--) {
                Block b = p.getLocation().getBlock().getRelative(dx, dy, dz);
                if (b.getRelative(0, -1, 0).isSolid() && b.isPassable() && !b.isLiquid() && b.getRelative(0, 1, 0).isPassable() && !b.getRelative(0, 1, 0).isLiquid()
                        && !b.getType().name().endsWith("FIRE") && !b.getRelative(0, -1, 0).getType().name().matches("MAGMA_BLOCK|CACTUS|.*CAMPFIRE|.*FENCE.*|.*WALL")) {
                    Location l = b.getLocation().add(0.5, 0, 0.5);
                    return p.hasLineOfSight(l.clone().add(0, 1, 0)) ? l : null;
                }
            }
        }
        return null;
    }

    private Villager spawn(Location at, Guest g, String name) {
        spawning = true;
        try {
            return at.getWorld().spawn(at, Villager.class, v -> {
                v.setPersistent(false);
                v.setAI(false);
                v.setInvulnerable(true);
                v.setSilent(true);
                v.setCollidable(false);
                v.setAdult();
                v.setVillagerType(g.type());
                v.setProfession(g.job());
                v.setVillagerLevel(5);
                v.customName(Text.c(name));
                v.setCustomNameVisible(true);
            });
        } finally {
            spawning = false;
        }
    }

    /** 领地关了刷怪也不拦我们自己放的客人。 */
    @EventHandler(priority = EventPriority.HIGHEST)
    public void onSpawn(CreatureSpawnEvent e) {
        if (spawning) {
            e.setCancelled(false);
        }
    }

    private void keepSettled() {
        ConfigurationSection s = plugin.shared("settled");
        for (String id : s.getKeys(false)) {
            Guest g = guests.get(id);
            Villager now = settled.get(id);
            Location l = g == null ? null : plugin.location(g.house());
            if (l == null || !l.isChunkLoaded() || now != null && now.isValid()) {
                continue;
            }
            settled.put(id, spawn(l, g, g.name() + " &7住在桃花源"));
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onClick(PlayerInteractEntityEvent e) {
        if (!(e.getRightClicked() instanceof Villager v)) {
            return;
        }
        Player p = e.getPlayer();
        for (var x : settled.entrySet()) {
            if (v.equals(x.getValue())) {
                e.setCancelled(true);
                if (e.getHand() == EquipmentSlot.HAND) {
                    Guest g = guests.get(x.getKey());
                    List<String> friends = plugin.shared("settled").getStringList(x.getKey());
                    p.sendMessage(Text.c("&d[来客] " + g.name() + "&f：桃花源真好，住下就不想走了。我的老朋友有：&e" + String.join("、", friends)));
                }
                return;
            }
        }
        for (var x : here.entrySet()) {
            if (v.equals(x.getValue())) {
                e.setCancelled(true);
                if (e.getHand() == EquipmentSlot.HAND) {
                    if (x.getKey().equals(p.getUniqueId())) {
                        serve(p, 0);
                    } else {
                        p.sendMessage(Text.c("&d[来客] &7这是别人家的客人。"));
                    }
                }
                return;
            }
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onHurt(EntityDamageEvent e) {
        if (e.getEntity() instanceof Villager v && (here.containsValue(v) || settled.containsValue(v))) {
            e.setCancelled(true);
        }
    }

    private static String pick(List<String> l) {
        return l.isEmpty() ? "你好呀。" : l.get(ThreadLocalRandom.current().nextInt(l.size()));
    }

    // ---------- 界面 ----------

    private int love(Player p, Guest g) {
        return data(p).getInt("love." + g.id());
    }

    private int heart(int love) {
        return (int) hearts.stream().filter(h -> love >= h).count();
    }

    private String heartText(int love) {
        int n = heart(love);
        return "&c" + "❤".repeat(n) + "&8" + "❤".repeat(hearts.size() - n);
    }

    void open(Player p) {
        Gui g = new Gui(p, "桃源来客", "laike");
        List<String> w = waiting(p);
        int max = plugin.getConfig().getInt("guests.max-waiting", 5);
        g.set(4, Material.PINK_BED, "&d&l桃源来客", List.of("&f客人会到你自己的领地或地皮做客，", "&f讨一样东西。给了就涨交情。", "",
                "&f每天最多来 &e" + plugin.getConfig().getIntegerList("guests.arrive-minutes").size() + " &f位，在线的时候来。", "&f没招待的会一直等你，最多等 &e" + max + " &f位。"), null);
        int slot = 20;
        for (int i = 0; i < Math.min(5, w.size()); i++) {
            String[] a = w.get(i).split(" ");
            Guest x = guests.get(a[0]);
            Group c = plugin.group(a[1]);
            if (x == null || c == null) {
                continue;
            }
            int n = i;
            int need = Integer.parseInt(a[2]);
            g.set(slot++, x.icon(), x.name(), List.of("&7" + x.about(), "", "&f想要：&e" + c.name() + " ×" + need, "&f你背包里有 " + (c.count(p) >= need ? "&a" : "&c") + c.count(p),
                    "&f交情 " + heartText(love(p, x)), "", "&a点击招待"), t -> serve(p, n));
        }
        if (w.isEmpty()) {
            g.set(22, Material.CLOCK, "&7现在没有客人", List.of("&f在线待一会儿就会有人来。", "&f来了会在聊天框告诉你。"), null);
        }
        g.set(39, Material.BOOK, "&e交情簿", List.of("&f常来的客人，和你的交情。", "&f交情每到一颗心，都有来信和礼物。", "", "&a点击查看"), t -> book(p));
        int mail = data(p).getStringList("mail").size();
        g.set(41, Material.WRITABLE_BOOK, "&b来信" + (mail > 0 ? " &e" + mail + " 封没拆" : ""), List.of("&f客人寄来的信，里面夹着礼物。", "", mail > 0 ? "&a点击全部拆开" : "&7现在没有新的信"), t -> {
            letters(p);
            open(p);
        });
        g.open();
    }

    private void serve(Player p, int index) {
        List<String> w = waiting(p);
        if (index >= w.size()) {
            open(p);
            return;
        }
        String[] a = w.get(index).split(" ");
        Guest x = guests.get(a[0]);
        Group c = plugin.group(a[1]);
        int need = Integer.parseInt(a[2]);
        if (x == null || c == null) { // 客人被改没了，直接划掉
            drop(p, index);
            open(p);
            return;
        }
        Gui g = new Gui(p, "招待客人", "zhaodai");
        g.set(4, x.icon(), x.name(), List.of("&7" + x.about(), "&f交情 " + heartText(love(p, x))), null);
        List<String> lore = new ArrayList<>();
        c.text().forEach(t -> lore.add("&7" + t));
        lore.add("");
        lore.add("&f背包里有 " + (c.count(p) >= need ? "&a" : "&c") + c.count(p) + " &7/ " + need);
        g.set(22, c.icon(), "&f想要 &e" + c.name() + " ×" + need, lore, null);
        boolean home = plugin.land().home(p);
        g.set(38, Material.CAKE, "&a&l招待", List.of("&f把东西交给客人，交情 &c+" + plugin.getConfig().getInt("guests.love", 20), "&f客人会留下一点茶钱。", "",
                !home ? "&c要在自己的领地或地皮里才能招待" : c.count(p) < need ? "&c东西还不够，放在背包里就行" : "&a点击招待"), t -> give(p, index, w.get(index)));
        g.set(42, Material.OAK_DOOR, "&7送客", List.of("&f拿不出来就客气地送走。", "&f不扣交情，今天的名额也不会补。", "", "&c点击送客"), t -> {
            if (index < waiting(p).size() && waiting(p).get(index).equals(w.get(index))) {
                drop(p, index);
                p.sendMessage(Text.c("&d[来客] " + x.name() + "&f：没事没事，下回再来看你。"));
            }
            open(p);
        });
        g.back(() -> open(p));
        g.open();
    }

    private void drop(Player p, int index) {
        List<String> w = new ArrayList<>(waiting(p));
        w.remove(index);
        data(p).set("waiting", w);
        plugin.dirty();
        if (index == 0) {
            Villager v = here.remove(p.getUniqueId());
            if (v != null) {
                v.getWorld().spawnParticle(Particle.HEART, v.getLocation().add(0, 2, 0), 5, 0.3, 0.3, 0.3);
                v.remove();
            }
            athome.put(p.getUniqueId(), 0);
        }
    }

    private void give(Player p, int index, String line) {
        List<String> w = waiting(p);
        String[] a = line.split(" ");
        Guest x = guests.get(a[0]);
        Group c = plugin.group(a[1]);
        int need = Integer.parseInt(a[2]);
        if (index >= w.size() || !w.get(index).equals(line) || !plugin.land().home(p) || c.count(p) < need) {
            serve(p, index);
            return;
        }
        double value = c.take(p, need).entrySet().stream().mapToDouble(e -> plugin.prices().of(e.getKey()) * e.getValue()).sum();
        long money = Math.clamp(Math.round(value * plugin.getConfig().getDouble("guests.tea-rate", 1.5)), plugin.getConfig().getInt("guests.tea-min", 30), plugin.getConfig().getInt("guests.tea-max", 400));
        drop(p, index);
        plugin.earn(p, money);
        p.sendMessage(Text.c("&d[来客] " + x.name() + "&f：" + pick(x.thanks()) + " &7（茶钱 " + money + " 金币）"));
        p.playSound(p, Sound.ENTITY_VILLAGER_YES, 0.8f, 1);
        love(p, x.id(), plugin.getConfig().getInt("guests.love", 20));
        plugin.pets().found(p, "guest");
        plugin.getLogger().info(p.getName() + " 招待了 " + x.id() + "，" + need + " 个 " + c.id());
        open(p);
    }

    void love(Player p, String id, int add) {
        Guest g = guests.get(id);
        if (g == null) {
            return;
        }
        ConfigurationSection d = data(p);
        int old = love(p, g);
        int now = Math.min(hearts.getLast(), old + add);
        d.set("love." + id, now);
        List<String> mail = new ArrayList<>(d.getStringList("mail"));
        for (int h = heart(old); h < heart(now); h++) {
            mail.add(id + " " + h);
            p.sendMessage(Text.c("&d[来客] &f你和 " + g.name() + " &f的交情到了 " + heartText(hearts.get(h)) + "&f，TA 寄来一封信。&a/laike"));
        }
        d.set("mail", mail);
        if (heart(old) < hearts.size() && heart(now) == hearts.size()) {
            List<String> friends = new ArrayList<>(plugin.shared("settled").getStringList(id));
            friends.add(p.getName());
            plugin.shared("settled").set(id, friends);
            if (friends.size() == 1) {
                Bukkit.broadcast(Text.c("&d[来客] &e" + p.getName() + " &f的老朋友 " + g.name() + " &f搬进桃花源住下了！"));
            }
        }
        plugin.save();
    }

    /** 拆信：先划掉再给东西。 */
    private void letters(Player p) {
        ConfigurationSection d = data(p);
        List<String> mail = d.getStringList("mail");
        if (mail.isEmpty()) {
            return;
        }
        if (java.util.Arrays.stream(p.getInventory().getStorageContents()).filter(i -> i == null || i.isEmpty()).count() < Math.min(9, mail.size() * 2)) {
            p.sendMessage(Text.c("&d[来客] &c背包太满了，先腾几格再拆信。"));
            return;
        }
        d.set("mail", null);
        plugin.save();
        for (String m : mail) {
            Guest g = guests.get(m.split(" ")[0]);
            int h = Integer.parseInt(m.split(" ")[1]);
            if (g == null || h >= g.gifts().size()) {
                continue;
            }
            Gift gift = g.gifts().get(h);
            p.sendMessage(Text.c("&d✉ " + g.name() + "&f的信：&7" + g.letters().get(h)));
            p.sendMessage(Text.c("&d✉ &f夹着礼物：" + gift.text()));
            plugin.run(p, gift.commands());
            gift.items().forEach(i -> keepsake(p, i));
        }
        p.playSound(p, Sound.ITEM_BOOK_PAGE_TURN, 1, 1);
    }

    /** 「材质 数量」给原版东西；「head 贴图编号 名字」给能摆的装饰头颅。 */
    private void keepsake(Player p, String s) {
        String[] a = s.trim().split("\\s+", 3);
        if (!a[0].equals("head")) {
            plugin.give(p, new ItemStack(plugin.material(a[0]), Integer.parseInt(a[1])));
            return;
        }
        ItemStack it = new ItemStack(Material.PLAYER_HEAD);
        it.editMeta(SkullMeta.class, m -> {
            PlayerProfile pr = Bukkit.createProfile(UUID.nameUUIDFromBytes(a[1].getBytes(StandardCharsets.UTF_8)));
            String json = "{\"textures\":{\"SKIN\":{\"url\":\"http://textures.minecraft.net/texture/" + a[1] + "\"}}}";
            pr.setProperty(new ProfileProperty("textures", Base64.getEncoder().encodeToString(json.getBytes(StandardCharsets.UTF_8))));
            m.setPlayerProfile(pr);
            m.itemName(Text.c("&d" + a[2]));
            m.lore(List.of(Text.c("&7客人送的纪念品，可以摆在家里")));
        });
        plugin.give(p, it);
    }

    private void book(Player p) {
        Gui g = new Gui(p, "交情簿", "jiaoqing");
        int[] at = {10, 12, 14, 16, 28, 30, 32, 34};
        int i = 0;
        for (Guest x : guests.values()) {
            if (i >= at.length) {
                break;
            }
            int love = love(p, x);
            List<String> lore = new ArrayList<>(List.of("&7" + x.about(), "", "&f交情 " + heartText(love) + " &7" + love + " / " + hearts.getLast(), "&f常讨：&7"
                    + String.join("、", x.asks().stream().map(a -> plugin.group(a.group()).name()).distinct().toList()), ""));
            for (int h = 0; h < hearts.size(); h++) {
                lore.add((heart(love) > h ? "&a✔ " : "&7· ") + (h + 1) + " 颗心：" + x.gifts().get(h).text());
            }
            lore.add("");
            lore.add(heart(love) == hearts.size() ? "&d已经搬进桃花源住下了" : "&7满了就搬进主城住下");
            g.set(at[i++], x.icon(), x.name(), lore, null);
        }
        g.back(() -> open(p));
        g.open();
    }
}
