package pw.mc1800.sg.rpg;

import dev.aurelium.auraskills.api.AuraSkillsApi;
import dev.aurelium.auraskills.api.event.skill.SkillLevelUpEvent;
import dev.aurelium.auraskills.api.skill.Skills;
import dev.aurelium.auraskills.api.user.SkillsUser;
import net.milkbowl.vault.economy.Economy;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Sound;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.AbstractArrow;
import org.bukkit.entity.Enemy;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Player;
import org.bukkit.entity.Projectile;
import org.bukkit.entity.Trident;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.entity.EntityShootBowEvent;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.persistence.PersistentDataType;

import java.io.File;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import pw.mc1800.sg.look.Look;

/**
 * 战斗天赋 /tianfu：战斗技能每 5 级 1 点，最多 20 点，四个分支各要 10 点，点不满全部。
 * 只对怪物生效。一个分支点满，伤害合计不超过约 25%（用户 2026-12-29 定）。开关和数值在 talents.yml。
 */
final class Talents implements Listener {

    enum Branch {
        SWORD("剑", Material.DIAMOND_SWORD, "打小怪，越打越疼"),
        HEAVY("重兵", Material.MACE, "斧头和重锤，只对精英、首领、世界 BOSS 有用"),
        SHIELD("盾", Material.SHIELD, "扛得住，挡完反打"),
        BOW("弓弩", Material.CROSSBOW, "打一群，打远处");

        final String label;
        final Material icon;
        final String text;

        Branch(String label, Material icon, String text) {
            this.label = label;
            this.icon = icon;
            this.text = text;
        }
    }

    /** id 存在玩家身上，上线后不能改。per 是每级加多少（百分数或个数）。 */
    enum Node {
        BLADE("blade", Branch.SWORD, "利刃", 4, 2, Material.IRON_SWORD, "用剑打怪，伤害 +{v}%"),
        COMBO("combo", Branch.SWORD, "连斩", 3, 1, Material.BLAZE_POWDER, "5 秒内接着打同一只怪，每一下多 {v}% 伤害，最多叠 5 下"),
        SWEEP("sweep", Branch.SWORD, "横扫", 3, 10, Material.FEATHER, "剑横扫带到的怪，伤害 +{v}%"),
        CRUSH("crush", Branch.HEAVY, "重击", 4, 3, Material.IRON_AXE, "用斧头、重锤打精英和首领，伤害 +{v}%"),
        SUNDER("sunder", Branch.HEAVY, "破甲", 3, 3, Material.ANVIL, "打中精英或首领后 6 秒内，斧头、重锤对它再 +{v}%"),
        STEADY("steady", Branch.HEAVY, "站稳", 3, 3, Material.IRON_BOOTS, "打中精英或首领后 3 秒内，受到怪物的伤害 -{v}%"),
        GUARD("guard", Branch.SHIELD, "坚盾", 4, 2, Material.IRON_CHESTPLATE, "手里拿着盾，受到怪物的伤害 -{v}%"),
        COUNTER("counter", Branch.SHIELD, "反击", 3, 8, Material.GOLDEN_SWORD, "举盾挡下怪物攻击后 3 秒内，近战伤害 +{v}%"),
        RECOVER("recover", Branch.SHIELD, "喘息", 3, 1, Material.GLISTERING_MELON_SLICE, "举盾挡下怪物攻击回 {v} 点血，5 秒一次（2 点是一颗心）"),
        STRING("string", Branch.BOW, "劲弦", 4, 2, Material.BOW, "弓弩打怪，伤害 +{v}%"),
        FAR("far", Branch.BOW, "远射", 3, 5, Material.SPYGLASS, "离得越远越疼，隔 24 格以上 +{v}%"),
        PIERCE("pierce", Branch.BOW, "穿透", 3, 1, Material.ARROW, "箭多穿 {v} 只怪");

        final String id;
        final Branch branch;
        final String label;
        final int max;
        final double per;
        final Material icon;
        final String text;

        Node(String id, Branch branch, String label, int max, double per, Material icon, String text) {
            this.id = id;
            this.branch = branch;
            this.label = label;
            this.max = max;
            this.per = per;
            this.icon = icon;
            this.text = text;
        }
    }

    private static final int COMBO_HITS = 5;
    private static final long COMBO_MS = 5000;
    private static final long SUNDER_MS = 6000;
    private static final long STEADY_MS = 3000;
    private static final long COUNTER_MS = 3000;
    private static final long RECOVER_MS = 5000;
    private static final double FAR_BLOCKS = 24;
    private static final int[] COLUMNS = {3, 5, 7};
    private static final int RESPEC = 47;

    private static final class Holder implements InventoryHolder {
        Inventory inv;
        final Map<Integer, Node> nodes = new HashMap<>();
        /** 洗点要点两次。 */
        boolean sure;

        @Override
        public Inventory getInventory() {
            return inv;
        }
    }

    /** 打斗时临时记的东西，下线就丢。 */
    private static final class Fight {
        UUID combo;
        int hits;
        long comboAt;
        UUID sundered;
        long sunderAt;
        long blockAt;
        long recoverAt;
    }

    private final RpgPlugin plugin;
    private final NamespacedKey key;
    private final Map<UUID, Fight> fights = new HashMap<>();
    private final Map<UUID, Map<Node, Integer>> cache = new HashMap<>();
    private final Map<Node, Double> per = new EnumMap<>(Node.class);
    private boolean enabled;
    private int every;
    private int most;
    private long cost;
    private List<String> worlds = List.of();
    private List<String> regions = List.of();

    Talents(RpgPlugin plugin) {
        this.plugin = plugin;
        this.key = new NamespacedKey(plugin, "talents");
    }

    void load() {
        File f = new File(plugin.getDataFolder(), "talents.yml");
        if (!f.exists()) {
            plugin.saveResource("talents.yml", false);
        }
        YamlConfiguration y = YamlConfiguration.loadConfiguration(f);
        enabled = y.getBoolean("enabled", false);
        every = Math.max(1, y.getInt("levels-per-point", 5));
        most = y.getInt("max-points", 20);
        cost = y.getLong("respec-cost", 10_000);
        worlds = y.getStringList("disabled-worlds");
        regions = y.getStringList("disabled-regions");
        for (Node n : Node.values()) {
            per.put(n, y.getDouble("per-level." + n.id, n.per));
        }
        cache.clear();
    }

    // ---------- 点数 ----------

    static Map<Node, Integer> parse(String s) {
        Map<Node, Integer> m = new EnumMap<>(Node.class);
        for (String part : s == null ? new String[0] : s.split(",")) {
            String[] a = part.split(":");
            for (Node n : Node.values()) {
                if (a.length == 2 && n.id.equals(a[0]) && a[1].matches("\\d{1,2}")) {
                    m.put(n, Math.min(n.max, Integer.parseInt(a[1])));
                }
            }
        }
        return m;
    }

    static String write(Map<Node, Integer> m) {
        List<String> l = new ArrayList<>();
        m.forEach((n, v) -> l.add(n.id + ":" + v));
        return String.join(",", l);
    }

    private Map<Node, Integer> of(Player p) {
        return cache.computeIfAbsent(p.getUniqueId(), k -> parse(p.getPersistentDataContainer().get(key, PersistentDataType.STRING)));
    }

    private void store(Player p, Map<Node, Integer> m) {
        p.getPersistentDataContainer().set(key, PersistentDataType.STRING, write(m));
        cache.put(p.getUniqueId(), m);
    }

    private static int spent(Map<Node, Integer> m) {
        return m.values().stream().mapToInt(Integer::intValue).sum();
    }

    static int points(int level, int every, int most) {
        return Math.min(most, level / every);
    }

    /** 技能数据还没读好时是 -1。 */
    private int level(Player p) {
        SkillsUser u = AuraSkillsApi.get().getUser(p.getUniqueId());
        return u == null || !u.isLoaded() ? -1 : u.getSkillLevel(Skills.FIGHTING);
    }

    private int left(Player p) {
        return points(Math.max(0, level(p)), every, most) - spent(of(p));
    }

    private double value(Player p, Node n) {
        return of(p).getOrDefault(n, 0) * per.get(n);
    }

    // ---------- 生效 ----------

    private boolean on(Player p) {
        if (!enabled || of(p).isEmpty() || worlds.contains(p.getWorld().getName())) {
            return false;
        }
        Location l = p.getLocation();
        for (String r : regions) { // 世界 x1 z1 x2 z2
            String[] a = r.trim().split("\\s+");
            if (a.length == 5 && a[0].equals(l.getWorld().getName()) && l.getBlockX() >= Integer.parseInt(a[1]) && l.getBlockZ() >= Integer.parseInt(a[2])
                    && l.getBlockX() <= Integer.parseInt(a[3]) && l.getBlockZ() <= Integer.parseInt(a[4])) {
                return false;
            }
        }
        return true;
    }

    private Fight fight(Player p) {
        return fights.computeIfAbsent(p.getUniqueId(), k -> new Fight());
    }

    private static Entity source(Entity by) {
        return by instanceof Projectile pr && pr.getShooter() instanceof Entity s ? s : by;
    }

    private static boolean monster(Entity e) {
        return !(e instanceof Player) && (e instanceof Enemy || io.lumine.mythic.bukkit.MythicBukkit.inst().getMobManager().isMythicMob(e));
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onAttack(EntityDamageByEntityEvent e) {
        if (!(source(e.getDamager()) instanceof Player p) || !on(p) || !monster(e.getEntity())) {
            return;
        }
        double k = 1;
        if (e.getDamager() instanceof AbstractArrow a && !(a instanceof Trident)) {
            k = bow(p, e.getEntity());
        } else if (e.getDamager() == p && (e.getCause() == EntityDamageEvent.DamageCause.ENTITY_ATTACK || e.getCause() == EntityDamageEvent.DamageCause.ENTITY_SWEEP_ATTACK)) {
            k = melee(p, e.getEntity(), e.getCause() == EntityDamageEvent.DamageCause.ENTITY_SWEEP_ATTACK);
        }
        if (k != 1) {
            e.setDamage(e.getDamage() * k);
        }
    }

    private double bow(Player p, Entity victim) {
        double k = 1 + value(p, Node.STRING) / 100;
        double far = value(p, Node.FAR);
        if (far > 0 && victim.getWorld() == p.getWorld()) {
            k *= 1 + far / 100 * Math.min(1, victim.getLocation().distance(p.getLocation()) / FAR_BLOCKS);
        }
        return k;
    }

    private double melee(Player p, Entity victim, boolean sweep) {
        Fight f = fight(p);
        long now = System.currentTimeMillis();
        String held = p.getInventory().getItemInMainHand().getType().name();
        double k = 1;
        if (held.endsWith("_SWORD")) {
            k += value(p, Node.BLADE) / 100;
            if (sweep) {
                return k * (1 + value(p, Node.SWEEP) / 100) * counter(p, f, now);
            }
            f.hits = victim.getUniqueId().equals(f.combo) && now - f.comboAt <= COMBO_MS ? Math.min(COMBO_HITS, f.hits + 1) : 0;
            f.combo = victim.getUniqueId();
            f.comboAt = now;
            k *= 1 + value(p, Node.COMBO) * f.hits / 100;
        } else if ((held.endsWith("_AXE") || held.equals("MACE")) && plugin.gems().elite(victim)) {
            k += value(p, Node.CRUSH) / 100;
            if (victim.getUniqueId().equals(f.sundered) && now - f.sunderAt <= SUNDER_MS) {
                k *= 1 + value(p, Node.SUNDER) / 100;
            }
            f.sundered = victim.getUniqueId();
            f.sunderAt = now;
        }
        return k * counter(p, f, now);
    }

    private double counter(Player p, Fight f, long now) {
        return now - f.blockAt <= COUNTER_MS ? 1 + value(p, Node.COUNTER) / 100 : 1;
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onHurt(EntityDamageByEntityEvent e) {
        if (!(e.getEntity() instanceof Player p) || !on(p) || !monster(source(e.getDamager()))) {
            return;
        }
        double cut = 1;
        if (p.getInventory().getItemInMainHand().getType() == Material.SHIELD || p.getInventory().getItemInOffHand().getType() == Material.SHIELD) {
            cut *= 1 - value(p, Node.GUARD) / 100;
        }
        Fight f = fights.get(p.getUniqueId());
        if (f != null && System.currentTimeMillis() - f.sunderAt <= STEADY_MS) {
            cut *= 1 - value(p, Node.STEADY) / 100;
        }
        if (cut != 1) {
            e.setDamage(e.getDamage() * cut);
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onBlock(EntityDamageByEntityEvent e) {
        if (!(e.getEntity() instanceof Player p) || !on(p) || !HeavyShield.blocked(e) || !monster(source(e.getDamager()))) {
            return;
        }
        Fight f = fight(p);
        long now = System.currentTimeMillis();
        f.blockAt = now;
        double heal = value(p, Node.RECOVER);
        if (heal > 0 && now - f.recoverAt >= RECOVER_MS) {
            f.recoverAt = now;
            plugin.getServer().getScheduler().runTask(plugin, () -> { // 等这一下结算完再回
                if (p.isOnline() && !p.isDead()) {
                    p.heal(heal);
                }
            });
        }
    }

    /** 要在诸葛连弩（MONITOR）照着这支箭加发之前改好。 */
    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onShoot(EntityShootBowEvent e) {
        if (e.getEntity() instanceof Player p && on(p) && e.getProjectile() instanceof AbstractArrow a) {
            int more = (int) value(p, Node.PIERCE);
            if (more > 0) {
                a.setPierceLevel(Math.min(127, a.getPierceLevel() + more));
            }
        }
    }

    // ---------- 提醒 ----------

    @EventHandler(priority = EventPriority.MONITOR)
    public void onLevel(SkillLevelUpEvent e) {
        if (enabled && e.getSkill() == Skills.FIGHTING && e.getLevel() % every == 0 && e.getLevel() / every <= most) {
            e.getPlayer().sendMessage(GearItems.c("&6[天赋] &f战斗升到 " + e.getLevel() + " 级，得到 &e1 &f点天赋。输入 &a/tianfu &f去点。"));
        }
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent e) {
        Player p = e.getPlayer();
        cache.remove(p.getUniqueId());
        if (enabled) {
            Bukkit.getScheduler().runTaskLater(plugin, () -> {
                if (p.isOnline() && left(p) > 0) {
                    p.sendMessage(GearItems.c("&6[天赋] &f你还有 &e" + left(p) + " &f点天赋没用，输入 &a/tianfu &f去点。"));
                }
            }, 200);
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        fights.remove(e.getPlayer().getUniqueId());
        cache.remove(e.getPlayer().getUniqueId());
    }

    // ---------- 界面 ----------

    void open(Player p) {
        open(p, false);
    }

    private void open(Player p, boolean sure) {
        if (!enabled) {
            plugin.send(p, "<red>这个区还没开天赋");
            return;
        }
        if (level(p) < 0) {
            plugin.send(p, "<red>技能数据还在读，过几秒再试");
            return;
        }
        Holder h = new Holder();
        h.sure = sure;
        h.inv = Bukkit.createInventory(h, 54, Look.title(GearItems.c("&8战斗天赋"), "tf"));
        Map<Node, Integer> mine = of(p);
        int left = left(p);
        h.inv.setItem(4, ExchangeMenu.icon(Material.NETHER_STAR, "&6&l还能点 &e" + Math.max(0, left) + " &6&l点", List.of(
                "&f战斗技能每 " + every + " 级得 1 点，最多 " + most + " 点",
                "&f你现在战斗 &e" + level(p) + " &f级，已经用了 &e" + spent(mine) + " &f点",
                "&f每个分支点满要 10 点，点不满全部，挑着点",
                "",
                "&7只对怪物有用；演武场和深渊之塔里不生效")));
        for (Branch b : Branch.values()) {
            int row = (b.ordinal() + 1) * 9;
            int sum = mine.entrySet().stream().filter(x -> x.getKey().branch == b).mapToInt(Map.Entry::getValue).sum();
            h.inv.setItem(row + 1, ExchangeMenu.icon(b.icon, "&6&l" + b.label + " &e" + sum + "&7/10", List.of("&f" + b.text)));
            int i = 0;
            for (Node n : Node.values()) {
                if (n.branch == b) {
                    int slot = row + COLUMNS[i++];
                    h.nodes.put(slot, n);
                    h.inv.setItem(slot, icon(n, mine.getOrDefault(n, 0), left));
                }
            }
        }
        h.inv.setItem(RESPEC, ExchangeMenu.icon(sure ? Material.RED_DYE : Material.SUNFLOWER, sure ? "&c&l再点一次就洗点" : "&e洗点", List.of(
                "&f收 &6" + String.format("%,d", cost) + " 金币&f，用掉的点全部退回来", "&7已经用了 " + spent(mine) + " 点")));
        h.inv.setItem(49, ExchangeMenu.icon(Material.BARRIER, "&c关闭", List.of()));
        ExchangeMenu.border(h.inv, Material.ORANGE_STAINED_GLASS_PANE);
        Look.auto(p, h.inv);
        p.openInventory(h.inv);
    }

    private org.bukkit.inventory.ItemStack icon(Node n, int have, int left) {
        List<String> lore = new ArrayList<>();
        if (have > 0) {
            lore.add("&f现在：" + n.text.replace("{v}", "&a" + num(have * per.get(n)) + "&f"));
        }
        if (have < n.max) {
            lore.add("&7下一级：" + n.text.replace("{v}", num((have + 1) * per.get(n))));
        }
        lore.add("");
        lore.add(have >= n.max ? "&a✔ 点满了" : left > 0 ? "&e点击加 1 点" : "&7没有点数了");
        return ExchangeMenu.icon(have > 0 ? n.icon : Material.GRAY_DYE, (have > 0 ? "&a" : "&7") + n.label + " &e" + have + "&7/" + n.max, lore);
    }

    private static String num(double v) {
        return v == Math.rint(v) ? String.valueOf((long) v) : String.valueOf(v);
    }

    @EventHandler
    public void onClick(InventoryClickEvent e) {
        if (!(e.getView().getTopInventory().getHolder(false) instanceof Holder h)) {
            return;
        }
        e.setCancelled(true);
        if (e.getClickedInventory() != h.inv || !e.isLeftClick() && !e.isRightClick() || !(e.getWhoClicked() instanceof Player p)) {
            return;
        }
        int slot = e.getSlot();
        plugin.getServer().getScheduler().runTask(plugin, () -> {
            if (!p.isOnline() || p.getOpenInventory().getTopInventory() != h.inv) {
                return;
            }
            if (slot == 49) {
                p.closeInventory();
            } else if (slot == RESPEC) {
                respec(p, h.sure);
            } else if (h.nodes.containsKey(slot)) {
                learn(p, h.nodes.get(slot));
            }
        });
    }

    @EventHandler
    public void onDrag(InventoryDragEvent e) {
        if (e.getView().getTopInventory().getHolder(false) instanceof Holder) {
            e.setCancelled(true);
        }
    }

    private void learn(Player p, Node n) {
        Map<Node, Integer> m = new EnumMap<>(Node.class);
        m.putAll(of(p));
        int have = m.getOrDefault(n, 0);
        if (left(p) <= 0 || have >= n.max) {
            p.playSound(p.getLocation(), Sound.BLOCK_NOTE_BLOCK_BASS, 1f, 0.8f);
            return;
        }
        m.put(n, have + 1);
        store(p, m);
        p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_LEVELUP, 0.6f, 1.6f);
        open(p);
    }

    private void respec(Player p, boolean sure) {
        int spent = spent(of(p));
        if (spent == 0) {
            p.sendMessage(GearItems.c("&6[天赋] &7你还没有点过，不用洗。"));
            return;
        }
        if (!sure) {
            open(p, true);
            return;
        }
        Economy eco = plugin.economy();
        if (eco == null || !eco.has(p, cost) || !eco.withdrawPlayer(p, cost).transactionSuccess()) {
            p.sendMessage(GearItems.c("&6[天赋] &c金币不够，洗点要 " + String.format("%,d", cost) + "。"));
            p.playSound(p.getLocation(), Sound.BLOCK_NOTE_BLOCK_BASS, 1f, 0.8f);
            return;
        }
        store(p, new EnumMap<>(Node.class));
        fights.remove(p.getUniqueId());
        plugin.getLogger().info(p.getName() + " 洗点，花 " + cost + "，退回 " + spent + " 点");
        p.sendMessage(GearItems.c("&6[天赋] &f洗好了，退回 &e" + spent + " &f点。"));
        open(p);
    }
}
