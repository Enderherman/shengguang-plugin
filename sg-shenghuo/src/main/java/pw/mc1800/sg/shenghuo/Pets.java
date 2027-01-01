package pw.mc1800.sg.shenghuo;

import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.Particle;
import org.bukkit.Sound;
import org.bukkit.Tag;
import org.bukkit.attribute.Attribute;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.attribute.AttributeModifier;
import org.bukkit.block.data.Ageable;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Breedable;
import org.bukkit.entity.Entity;
import org.bukkit.entity.EntityType;
import org.bukkit.entity.Item;
import org.bukkit.entity.Mob;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.BlockBreakEvent;
import org.bukkit.event.block.BlockDropItemEvent;
import org.bukkit.event.entity.CreatureSpawnEvent;
import org.bukkit.event.entity.EntityDamageEvent;
import org.bukkit.event.entity.EntityPortalEvent;
import org.bukkit.event.entity.EntityTargetEvent;
import org.bukkit.event.player.PlayerExpChangeEvent;
import org.bukkit.event.player.PlayerFishEvent;
import org.bukkit.event.player.PlayerInteractEntityEvent;
import org.bukkit.event.entity.PlayerLeashEntityEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.EquipmentSlotGroup;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;

/**
 * 小伙伴：同一时间带一只，主人练对应的技能它就涨经验，升级后在生活上帮一点忙。
 * 身体是不存盘的幼年动物，没有自己的主意，只会跟着主人；塔里和演武场不出来，也不帮忙。
 */
final class Pets implements Listener {

    /** 帮什么忙。数值 = 配置里每级多少 × 等级。 */
    enum Perk { MINE, CROP, FISH, WALK, FALL, SWIM, LUCK, EXP }

    record Kind(String id, String name, EntityType type, Material icon, Set<String> skills, Perk perk, double each, String perkText, String from, String way, String story) {
    }

    private static final Set<Material> DIG = Set.of(Material.DIRT, Material.GRASS_BLOCK, Material.SAND, Material.RED_SAND, Material.GRAVEL, Material.CLAY, Material.MUD, Material.SOUL_SAND, Material.SOUL_SOIL);

    private final ShenghuoPlugin plugin;
    private final NamespacedKey key;
    private final Map<String, Kind> kinds = new LinkedHashMap<>();
    private final Map<UUID, Mob> out = new HashMap<>();
    private final Map<UUID, Location> dropped = new HashMap<>();
    private boolean spawning;

    Pets(ShenghuoPlugin plugin) {
        this.plugin = plugin;
        this.key = new NamespacedKey(plugin, "pet");
    }

    int size() {
        return kinds.size();
    }

    void load() {
        Bukkit.getOnlinePlayers().forEach(this::hide);
        kinds.clear();
        ConfigurationSection all = plugin.getConfig().getConfigurationSection("pets.list");
        for (String id : all == null ? List.<String>of() : List.copyOf(all.getKeys(false))) {
            ConfigurationSection s = all.getConfigurationSection(id);
            try {
                EntityType t = EntityType.valueOf(s.getString("type"));
                if (!Mob.class.isAssignableFrom(t.getEntityClass())) {
                    throw new IllegalArgumentException(t + " 不能当小伙伴");
                }
                kinds.put(id, new Kind(id, s.getString("name", id), t, plugin.material(s.getString("icon")), new HashSet<>(s.getStringList("skills")),
                        Perk.valueOf(s.getString("perk")), s.getDouble("each"), s.getString("perk-text", ""), s.getString("from", ""), s.getString("way", ""), s.getString("story", "")));
            } catch (RuntimeException e) {
                plugin.getLogger().warning("小伙伴 " + id + " 写错了，先不放：" + e);
            }
        }
    }

    private ConfigurationSection data(Player p) {
        return plugin.data(p.getUniqueId(), "pets");
    }

    private List<String> have(Player p) {
        return data(p).getStringList("have");
    }

    private Kind active(Player p) {
        return kinds.get(data(p).getString("active", ""));
    }

    private int max() {
        return plugin.getConfig().getInt("pets.max-level", 30);
    }

    /** 从 level 级升到下一级要多少经验。 */
    private double next(int level) {
        return plugin.getConfig().getDouble("pets.xp-per-level", 300) * level;
    }

    private int level(Player p, Kind k) {
        return Math.max(1, data(p).getInt("level." + k.id(), 1));
    }

    private String nick(Player p, Kind k) {
        return data(p).getString("nick." + k.id(), k.name());
    }

    /** 塔、演武场这些地方不出来。 */
    private boolean banned(Player p) {
        return plugin.getConfig().getStringList("pets.disabled-worlds").contains(p.getWorld().getName())
                || plugin.getConfig().getStringList("pets.disabled-regions").stream().anyMatch(b -> Text.inside(b, p.getLocation()));
    }

    /** 现在帮得上多少忙；没带、不是这个本事、在塔里，都是 0。 */
    private double power(Player p, Perk perk) {
        Kind k = plugin.on("pets") ? active(p) : null;
        return k == null || k.perk() != perk || banned(p) ? 0 : k.each() * level(p, k);
    }

    // ---------- 经验和来历 ----------

    void gain(Player p, String skill, double amount) {
        Kind k = active(p);
        if (k == null || amount <= 0) {
            return;
        }
        int lv = level(p, k);
        if (lv >= max()) {
            return;
        }
        double xp = data(p).getDouble("xp." + k.id()) + amount * (skill == null || k.skills().contains(skill) ? 1 : plugin.getConfig().getDouble("pets.other-skill", 0.25));
        int now = lv;
        while (now < max() && xp >= next(now)) {
            xp -= next(now++);
        }
        data(p).set("xp." + k.id(), now >= max() ? 0 : xp);
        plugin.dirty();
        if (now > lv) {
            data(p).set("level." + k.id(), now);
            p.sendMessage(Text.c("&a[小伙伴] &f" + nick(p, k) + " &f升到 &e" + now + " 级&f了！" + perkText(k, now)));
            p.playSound(p, Sound.ENTITY_PLAYER_LEVELUP, 0.5f, 1.6f);
            refresh(p);
        }
    }

    private static String perkText(Kind k, int level) {
        double v = k.each() * level;
        return k.perkText().replace("{n}", v < 1 ? String.valueOf(Math.round(v * 1000) / 10.0).replaceAll("\\.0$", "") + "%" : String.valueOf(Math.round(v * 10) / 10.0).replaceAll("\\.0$", ""));
    }

    /** 做了一件能遇到小伙伴的事：偶尔遇到一只；做得够多还没遇到，就一定来。 */
    void found(Player p, String way) {
        if (!plugin.on("pets")) {
            return;
        }
        List<String> have = have(p);
        List<Kind> can = kinds.values().stream().filter(k -> k.way().equals(way) && !have.contains(k.id())).toList();
        if (can.isEmpty()) {
            return;
        }
        ConfigurationSection c = plugin.getConfig().getConfigurationSection("pets.ways." + way);
        if (c == null) {
            return;
        }
        int n = data(p).getInt("tries." + way) + 1;
        if (n < c.getInt("sure") && ThreadLocalRandom.current().nextDouble() >= c.getDouble("chance")) {
            data(p).set("tries." + way, n);
            plugin.dirty();
            return;
        }
        data(p).set("tries." + way, null);
        unlock(p, can.get(ThreadLocalRandom.current().nextInt(can.size())).id());
    }

    void unlock(Player p, String id) {
        Kind k = kinds.get(id);
        List<String> have = have(p);
        if (k == null || have.contains(id)) {
            return;
        }
        have.add(id);
        data(p).set("have", have);
        if (active(p) == null) {
            data(p).set("active", id);
        }
        plugin.save();
        plugin.getLogger().info(p.getName() + " 有了小伙伴 " + id);
        p.sendMessage(Text.c("&a[小伙伴] &f一只 " + k.name() + " &f决定跟着你了！&a点这里看看 &7/huoban").clickEvent(net.kyori.adventure.text.event.ClickEvent.runCommand("/huoban")));
        p.playSound(p, Sound.UI_TOAST_CHALLENGE_COMPLETE, 0.5f, 1.4f);
        refresh(p);
    }

    // ---------- 身体 ----------

    void joined(Player p) {
        refresh(p);
    }

    void hide(Player p) {
        Mob m = out.remove(p.getUniqueId());
        if (m != null) {
            m.remove();
        }
        modifiers(p, null);
    }

    /** 换了一只、升级了：身体重新放，加成重新算。 */
    private void refresh(Player p) {
        Mob m = out.remove(p.getUniqueId());
        if (m != null) {
            m.remove();
        }
        second(p);
    }

    void second(Player p) {
        Kind k = plugin.on("pets") && !banned(p) ? active(p) : null;
        modifiers(p, k);
        UUID id = p.getUniqueId();
        Mob m = out.get(id);
        boolean show = k != null && !p.isDead() && p.getGameMode() != org.bukkit.GameMode.SPECTATOR && !p.isInvisible() && !data(p).getBoolean("hidden");
        if (m != null && (!show || !m.isValid() || !m.getWorld().equals(p.getWorld()))) {
            m.remove();
            out.remove(id);
            m = null;
        }
        if (show && m == null && p.getLocation().isChunkLoaded()) {
            out.put(id, spawn(p, k));
        }
    }

    private Mob spawn(Player p, Kind k) {
        spawning = true;
        try {
            Mob m = (Mob) p.getWorld().spawn(beside(p), k.type().getEntityClass(), e -> {
                Mob x = (Mob) e;
                x.setPersistent(false);
                x.setInvulnerable(true);
                x.setSilent(true);
                x.setCollidable(false);
                x.setCanPickupItems(false);
                x.setRemoveWhenFarAway(false);
                x.customName(Text.c("&f" + nick(p, k) + " &7" + level(p, k) + " 级"));
                x.setCustomNameVisible(true);
                x.getPersistentDataContainer().set(key, org.bukkit.persistence.PersistentDataType.STRING, p.getUniqueId().toString());
                if (x instanceof org.bukkit.entity.Ageable a) {
                    a.setBaby();
                }
                if (x instanceof Breedable b) {
                    b.setAgeLock(true);
                }
            });
            Bukkit.getMobGoals().removeAllGoals(m);
            return m;
        } finally {
            spawning = false;
        }
    }

    private static Location beside(Player p) {
        Location l = p.getLocation();
        Location side = l.clone().add(l.getDirection().setY(0).rotateAroundY(Math.PI / 2).normalize().multiply(1.2));
        if (!Double.isFinite(side.getX()) || !side.getBlock().isPassable() || !side.clone().add(0, 1, 0).getBlock().isPassable()) {
            side = l;
        }
        side.setPitch(0);
        return side;
    }

    /** 每半秒：远了走过去，太远就挪到身边。 */
    void follow() {
        for (var x : out.entrySet()) {
            Player p = Bukkit.getPlayer(x.getKey());
            Mob m = x.getValue();
            if (p == null || !m.isValid() || !m.getWorld().equals(p.getWorld())) {
                continue;
            }
            double d = m.getLocation().distanceSquared(p.getLocation());
            boolean ground = p.isOnGround() || p.isInWater();
            if (d > 196 && ground || d > 2500 || m.getLocation().getY() < p.getLocation().getY() - 8 && ground) {
                m.teleport(beside(p));
            } else if (d > 9) {
                m.getPathfinder().moveTo(p, plugin.getConfig().getDouble("pets.speed", 1.4));
            } else {
                m.getPathfinder().stopPathfinding();
                m.lookAt(p);
            }
        }
    }

    private boolean pet(Entity e) {
        return e instanceof Mob m && out.containsValue(m);
    }

    private void modifiers(Player p, Kind k) {
        set(p, Attribute.BLOCK_BREAK_SPEED, AttributeModifier.Operation.ADD_SCALAR, k, Perk.MINE);
        set(p, Attribute.MOVEMENT_SPEED, AttributeModifier.Operation.ADD_SCALAR, k, Perk.WALK);
        set(p, Attribute.SAFE_FALL_DISTANCE, AttributeModifier.Operation.ADD_NUMBER, k, Perk.FALL);
        set(p, Attribute.OXYGEN_BONUS, AttributeModifier.Operation.ADD_NUMBER, k, Perk.SWIM);
        set(p, Attribute.LUCK, AttributeModifier.Operation.ADD_NUMBER, k, Perk.LUCK);
    }

    private void set(Player p, Attribute a, AttributeModifier.Operation op, Kind k, Perk perk) {
        AttributeInstance i = p.getAttribute(a);
        if (i == null) {
            return;
        }
        double want = k != null && k.perk() == perk ? k.each() * level(p, k) : 0;
        AttributeModifier now = i.getModifier(key);
        if ((now == null ? 0 : now.getAmount()) == want) {
            return;
        }
        i.removeModifier(key);
        if (want != 0) {
            i.addTransientModifier(new AttributeModifier(key, want, op, EquipmentSlotGroup.ANY));
        }
    }

    // ---------- 保护身体 ----------

    @EventHandler(priority = EventPriority.HIGHEST)
    public void onSpawn(CreatureSpawnEvent e) {
        if (spawning) {
            e.setCancelled(false);
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onClick(PlayerInteractEntityEvent e) {
        if (!pet(e.getRightClicked())) {
            return;
        }
        e.setCancelled(true);
        if (e.getHand() != EquipmentSlot.HAND) {
            return;
        }
        Player p = e.getPlayer();
        if (e.getRightClicked().equals(out.get(p.getUniqueId())) && p.isSneaking()) {
            open(p);
            return;
        }
        e.getRightClicked().getWorld().spawnParticle(Particle.HEART, e.getRightClicked().getLocation().add(0, 0.8, 0), 3, 0.2, 0.2, 0.2);
        p.playSound(p, Sound.ENTITY_CHICKEN_EGG, 0.4f, 1.8f);
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onHurt(EntityDamageEvent e) {
        if (pet(e.getEntity())) {
            e.setCancelled(true);
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onTarget(EntityTargetEvent e) {
        if (pet(e.getEntity()) || e.getTarget() != null && pet(e.getTarget())) {
            e.setCancelled(true);
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onLeash(PlayerLeashEntityEvent e) {
        if (pet(e.getEntity())) {
            e.setCancelled(true);
        }
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onPortal(EntityPortalEvent e) {
        if (pet(e.getEntity())) {
            e.setCancelled(true);
        }
    }

    // ---------- 帮忙 ----------

    /** 亲手收成熟的庄稼：偶尔多掉一份。庄稼要重新长，来回种拆刷不出来。 */
    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onCrop(BlockDropItemEvent e) {
        if (!Tag.CROPS.isTagged(e.getBlockState().getType()) && e.getBlockState().getType() != Material.NETHER_WART && e.getBlockState().getType() != Material.COCOA
                || !(e.getBlockState().getBlockData() instanceof Ageable a) || a.getAge() < a.getMaximumAge()) {
            return;
        }
        double c = power(e.getPlayer(), Perk.CROP);
        if (c > 0 && ThreadLocalRandom.current().nextDouble() < c && !e.getItems().isEmpty()) {
            Item first = e.getItems().getFirst();
            if (!first.getItemStack().hasItemMeta()) {
                first.getWorld().dropItemNaturally(first.getLocation(), first.getItemStack().clone());
            }
        }
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onBreak(BlockBreakEvent e) {
        Material m = e.getBlock().getType();
        Player p = e.getPlayer();
        if (p.getGameMode() != org.bukkit.GameMode.SURVIVAL) {
            return;
        }
        if (e.getBlock().getBlockData() instanceof Ageable a && a.getAge() == a.getMaximumAge() && (Tag.CROPS.isTagged(m) || m == Material.NETHER_WART || m == Material.COCOA)) {
            found(p, "crop");
        } else if (m.name().endsWith("_ORE") && !p.getInventory().getItemInMainHand().containsEnchantment(org.bukkit.enchantments.Enchantment.SILK_TOUCH)) {
            found(p, "ore");
        } else if (DIG.contains(m)) {
            Location last = dropped.put(p.getUniqueId(), e.getBlock().getLocation());
            if (!e.getBlock().getLocation().equals(last)) { // 同一格反复放、反复挖不算
                found(p, "dig");
            }
        }
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onFish(PlayerFishEvent e) {
        if (e.getState() == PlayerFishEvent.State.CAUGHT_FISH) {
            found(e.getPlayer(), "fish");
        } else if (e.getState() == PlayerFishEvent.State.FISHING) {
            double c = power(e.getPlayer(), Perk.FISH);
            if (c > 0) {
                e.getHook().setMinWaitTime((int) (e.getHook().getMinWaitTime() * (1 - c)));
                e.getHook().setMaxWaitTime((int) (e.getHook().getMaxWaitTime() * (1 - c)));
            }
        }
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void onExp(PlayerExpChangeEvent e) {
        double c = power(e.getPlayer(), Perk.EXP);
        if (c > 0 && e.getAmount() > 0) {
            double more = e.getAmount() * c;
            e.setAmount(e.getAmount() + (int) more + (ThreadLocalRandom.current().nextDouble() < more % 1 ? 1 : 0));
        }
    }

    // ---------- 界面 ----------

    void command(Player p, String[] a) {
        if (a.length >= 2 && a[0].equals("gaiming")) {
            rename(p, String.join(" ", Arrays.copyOfRange(a, 1, a.length)));
            return;
        }
        open(p);
    }

    /** 改名只留文字，不认颜色码。 */
    private void rename(Player p, String raw) {
        Kind k = active(p);
        String name = PlainTextComponentSerializer.plainText().serialize(Text.c(raw)).replaceAll("[&§\\p{Cntrl}]", "").strip();
        if (k == null || name.isEmpty() || name.length() > 10) {
            p.sendMessage(Text.c(k == null ? "&a[小伙伴] &c先带上一只再改名。" : "&a[小伙伴] &c名字要 1 到 10 个字。"));
            return;
        }
        data(p).set("nick." + k.id(), name);
        plugin.dirty();
        refresh(p);
        p.sendMessage(Text.c("&a[小伙伴] &f以后它就叫 " + name + " 了。"));
    }

    void open(Player p) {
        List<String> have = have(p);
        if (have.isEmpty()) {
            choose(p);
            return;
        }
        Kind k = active(p);
        Gui g = new Gui(p, "小伙伴", "huoban");
        g.set(4, Material.TURTLE_EGG, "&a&l小伙伴", List.of("&f带一只小动物，同一时间只能带一只。", "&f你练它拿手的技能，它就涨经验。", "&f别的技能也涨，只是慢一些。", "", "&f不加攻击，也不挡伤害。", "&f杀戮尖塔、深渊之塔、演武场里它不出来，", "&f也不帮忙。"), null);
        if (k != null) {
            g.set(13, face(k, "&f" + nick(p, k), describe(p, k), true), null);
        } else {
            g.set(13, Material.BARRIER, "&7现在没带小伙伴", List.of("&f点下面的小伙伴带上一只。"), null);
        }
        int[] at = {28, 29, 30, 31, 32, 33, 34, 37, 38, 39, 40, 41, 42, 43};
        int i = 0;
        for (Kind x : kinds.values()) {
            if (i >= at.length) {
                break;
            }
            if (!have.contains(x.id())) {
                g.set(at[i++], Gui.locked(List.of("&f怎么遇到：&e" + x.from())), null);
                continue;
            }
            List<String> lore = new ArrayList<>(describe(p, x));
            lore.add("");
            lore.add(x == k ? "&e正带着它" : "&a点击带上它");
            g.set(at[i++], face(x, "&f" + nick(p, x), lore, x == k), t -> {
                data(p).set("active", x.id());
                plugin.dirty();
                refresh(p);
                open(p);
            });
        }
        if (k != null) {
            boolean hidden = data(p).getBoolean("hidden");
            g.set(46, Material.ENDER_EYE, hidden ? "&a让它出来" : "&e让它先躲起来", List.of(hidden ? "&f现在看不见它，本事照样有用。" : "&f嫌挡眼睛就点一下，", hidden ? "&a点击让它出来" : "&f本事照样有用。"), t -> {
                data(p).set("hidden", !hidden);
                plugin.dirty();
                refresh(p);
                open(p);
            });
            g.set(52, Material.NAME_TAG, "&b改名", List.of("&f点击后在聊天框输入新名字，", "&f1 到 10 个字，不花钱。"), t -> {
                p.closeInventory();
                p.sendMessage(Text.c("&a[小伙伴] &e点这里，在后面打上新名字，再按回车。").clickEvent(net.kyori.adventure.text.event.ClickEvent.suggestCommand("/huoban gaiming ")));
            });
        }
        g.open();
    }

    /** 名字能改，外观的标记用编号：huli、正带着的是 huli带。 */
    private static org.bukkit.inventory.ItemStack face(Kind k, String name, List<String> lore, boolean on) {
        return pw.mc1800.sg.look.Look.mark(Gui.item(k.icon(), name, lore), on ? k.id() + "带" : k.id());
    }

    private List<String> describe(Player p, Kind k) {
        int lv = level(p, k);
        List<String> l = new ArrayList<>(List.of("&7" + k.story(), "", "&f等级 &e" + lv + " &7/ " + max()));
        if (lv < max()) {
            double xp = data(p).getDouble("xp." + k.id());
            l.add(Text.bar(xp / next(lv)) + " &7" + Text.num((long) xp) + " / " + Text.num((long) next(lv)));
        }
        l.add("&f本事：" + perkText(k, lv));
        if (lv < max()) {
            l.add("&7满级：" + perkText(k, max()).replace("&a", "&7"));
        }
        l.add("&f拿手：&e" + String.join("、", k.skills().stream().sorted().map(s -> plugin.getConfig().getString("pets.skill-names." + s, s)).toList()));
        return l;
    }

    /** 第一次打开：从几只里白送一只。 */
    private void choose(Player p) {
        Gui g = new Gui(p, "挑一只小伙伴", "huoban_xuan");
        g.set(4, Material.TURTLE_EGG, "&a&l挑一只带走", List.of("&f第一只白送，别的以后还能遇到。"), null);
        int slot = 20;
        for (String id : plugin.getConfig().getStringList("pets.starters")) {
            Kind k = kinds.get(id);
            if (k == null) {
                continue;
            }
            List<String> lore = new ArrayList<>(describe(p, k));
            lore.add("");
            lore.add("&a点击带走它");
            g.set(slot, face(k, "&f" + k.name(), lore, false), t -> {
                if (have(p).isEmpty()) {
                    unlock(p, id);
                }
                open(p);
            });
            slot += 2;
        }
        g.open();
    }
}
