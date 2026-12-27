package pw.mc1800.sg.zhuangxiu;

import org.bukkit.GameMode;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.BlockFace;
import org.bukkit.block.BlockState;
import org.bukkit.block.TileState;
import org.bukkit.block.data.BlockData;
import org.bukkit.block.data.type.Leaves;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.BlockPlaceEvent;
import org.bukkit.event.player.PlayerMoveEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.PlayerInventory;
import org.bukkit.util.BoundingBox;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * 跑步铺地：疾跑时把手里的方块铺到脚下和前面几格的空处（空气、水、岩浆、草丛），已有的地面不动。
 * 每块都发一次 BlockPlaceEvent，领地、地皮、公会地、主城的保护和放置记录照常管用。
 * 手续费攒着，每 10 秒扣一次整数部分：金币没有小数（OpenEco 小数位数是 0），也免得一秒写好几笔流水。关掉时不满 1 金币的零头不收。
 */
final class Paver implements Listener {

    private static final class Run {
        /** 正在铺的那一层的 y；跳起来时不变，没站稳过就是 MIN_VALUE */
        int level = Integer.MIN_VALUE;
        String world = "";
        double owed;
        long paid;
        int total;
        boolean usedUp;
        long pausedUntil;
        long hintAt;
    }

    private final ZhuangxiuPlugin plugin;
    private final Map<UUID, Run> runs = new HashMap<>();

    Paver(ZhuangxiuPlugin plugin) {
        this.plugin = plugin;
        plugin.getServer().getScheduler().runTaskTimer(plugin, () -> List.copyOf(runs.keySet()).forEach(id -> {
            Player p = plugin.getServer().getPlayer(id);
            if (p != null) {
                settle(p, runs.get(id));
            }
        }), 200, 200);
    }

    double openPrice() {
        return plugin.getConfig().getDouble("pave.open-price", 100);
    }

    double blockPrice() {
        return plugin.getConfig().getDouble("pave.block-price", 0.1);
    }

    boolean on(Player p) {
        return runs.containsKey(p.getUniqueId());
    }

    void toggle(Player p) {
        if (on(p)) {
            stop(p, "&e跑步铺地关掉了");
            return;
        }
        if (!plugin.getConfig().getBoolean("pave.enabled", false) || plugin.economy() == null) {
            p.sendMessage(Text.c("&c这个区没开跑步铺地"));
            return;
        }
        double price = openPrice();
        if (!plugin.economy().has(p, price + 1) || !plugin.economy().withdrawPlayer(p, price).transactionSuccess()) {
            p.sendMessage(Text.c("&c金币不够，开一次要 " + num(price) + " 金币，另外每铺一块 " + num(blockPrice()) + " 金币"));
            return;
        }
        Run r = new Run();
        r.world = p.getWorld().getName();
        if (onGround(p)) {
            r.level = (int) Math.floor(p.getLocation().getY() - 0.001);
        }
        runs.put(p.getUniqueId(), r);
        p.sendMessage(Text.c("&a跑步铺地开了，收 &6" + num(price) + " &a金币。&f手里拿完整的方块向前疾跑，脚下空的地方会自动铺上，每块 &6"
                + num(blockPrice()) + " &f金币，满 1 金币扣一次"));
        p.sendMessage(Text.c("&f不跑就不铺。再输 &e/pudi &f关掉，下线也会关"));
    }

    void stopAll() {
        for (Player p : plugin.getServer().getOnlinePlayers()) {
            stop(p, null);
        }
    }

    private void stop(Player p, String msg) {
        Run r = runs.remove(p.getUniqueId());
        if (r == null) {
            return;
        }
        settle(p, r);
        if (msg != null) {
            p.sendMessage(Text.c(msg + (r.total == 0 ? "" : "&f，这次铺了 &e" + r.total + " &f块，手续费 &6" + num(r.paid) + " &f金币")));
        }
    }

    private void settle(Player p, Run r) {
        long cost = (long) Math.floor(r.owed + 1e-6);
        if (cost > 0) {
            r.owed = Math.max(0, r.owed - cost);
            cost = Math.min(cost, (long) plugin.economy().getBalance(p));
            if (cost > 0 && plugin.economy().withdrawPlayer(p, cost).transactionSuccess()) {
                r.paid += cost;
            }
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        stop(e.getPlayer(), null);
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onMove(PlayerMoveEvent e) {
        Player p = e.getPlayer();
        Run r = runs.get(p.getUniqueId());
        if (r == null) {
            return;
        }
        Location to = e.getTo();
        String world = to.getWorld().getName();
        if (!world.equals(r.world) || p.isFlying() || p.isGliding() || p.isSwimming() || p.isInsideVehicle()
                || p.getGameMode() == GameMode.SPECTATOR || p.getGameMode() == GameMode.ADVENTURE) {
            r.level = Integer.MIN_VALUE;
            r.world = world;
            return;
        }
        if (onGround(p)) {
            r.level = (int) Math.floor(to.getY() - 0.001);
        } else if (r.level != Integer.MIN_VALUE && to.getY() < r.level + 0.5) {
            r.level = Integer.MIN_VALUE;   // 已经掉下去了，不在头顶乱铺
        }
        if (!p.isSprinting()) {
            return;
        }
        double dx = to.getX() - e.getFrom().getX();
        double dz = to.getZ() - e.getFrom().getZ();
        double len = Math.hypot(dx, dz);
        if (r.level == Integer.MIN_VALUE || len < 0.01 || System.currentTimeMillis() < r.pausedUntil) {
            return;
        }
        // 往前多铺一点，网络慢的人也不会踩空
        double ahead = plugin.getConfig().getDouble("pave.ahead", 2);
        for (double d = 0; d <= ahead; d += 0.5) {
            int x = (int) Math.floor(to.getX() + dx / len * d);
            int z = (int) Math.floor(to.getZ() + dz / len * d);
            if (!lay(p, r, to.getWorld(), x, r.level, z)) {
                return;
            }
        }
    }

    @SuppressWarnings("deprecation")   // 只用来判断铺哪一层，客户端乱报也只影响它自己
    private static boolean onGround(Player p) {
        return p.isOnGround();
    }

    /** 铺一格。返回 false 表示这一步先别往前铺了。 */
    private boolean lay(Player p, Run r, World w, int x, int y, int z) {
        if (y < w.getMinHeight() || y >= w.getMaxHeight() || !w.isChunkLoaded(x >> 4, z >> 4)) {
            return false;
        }
        Block b = w.getBlockAt(x, y, z);
        if (!b.isReplaceable()) {
            return true;
        }
        if (plugin.getConfig().getStringList("locked-worlds").contains(w.getName()) && !p.hasPermission("sg.zhuangxiu.admin")) {
            return pause(p, r, "&c这里不能铺地");
        }
        PlayerInventory inv = p.getInventory();
        ItemStack hand = inv.getItemInMainHand();
        BlockData data = usable(hand, b.getLocation());
        if (data == null) {
            if (hand.isEmpty() && r.usedUp) {
                r.usedUp = false;
                r.hintAt = 0;
                return pause(p, r, "&e手里的方块铺完了");
            }
            return pause(p, r, "&e手里要拿完整的普通方块才能铺（半砖、楼梯、沙子、箱子不行）");
        }
        if (!w.getWorldBorder().isInside(b.getLocation()) || !w.getNearbyEntities(BoundingBox.of(b)).isEmpty()) {
            return true;
        }
        if (!plugin.economy().has(p, r.owed + blockPrice())) {
            stop(p, "&c金币不够了，跑步铺地自动关掉");
            return false;
        }
        BlockState old = b.getState();
        b.setBlockData(data, true);
        BlockPlaceEvent e = new BlockPlaceEvent(b, old, b.getRelative(BlockFace.DOWN), hand.clone(), p, true, EquipmentSlot.HAND);
        plugin.getServer().getPluginManager().callEvent(e);
        if (e.isCancelled() || !e.canBuild()) {
            old.update(true, false);
            return pause(p, r, "&c这里不是你的地方，不能铺");
        }
        if (p.getGameMode() != GameMode.CREATIVE) {
            r.usedUp = take(inv, hand);
        }
        r.owed += blockPrice();
        r.total++;
        w.playSound(b.getLocation(), data.getSoundGroup().getPlaceSound(), 0.6f, 1);
        return true;
    }

    /** 先停两秒，别让提示和保护插件的消息刷屏。 */
    private static boolean pause(Player p, Run r, String msg) {
        long now = System.currentTimeMillis();
        r.pausedUntil = now + 2000;
        if (now > r.hintAt) {
            r.hintAt = now + 10_000;
            p.sendMessage(Text.c(msg));
        }
        return false;
    }

    /** 能铺的：没改过名、没带数据的完整方块，不会掉、里面不装东西。 */
    private static BlockData usable(ItemStack it, Location at) {
        Material m = it.getType();
        if (!m.isBlock() || m.isAir() || !m.isSolid() || m.hasGravity() || m == Material.TNT || it.hasItemMeta()) {
            return null;
        }
        BlockData d = m.createBlockData();
        if (d.createBlockState() instanceof TileState) {
            return null;
        }
        var boxes = d.getCollisionShape(at).getBoundingBoxes();
        if (boxes.size() != 1 || boxes.iterator().next().getVolume() < 0.999) {
            return null;
        }
        if (d instanceof Leaves l) {
            l.setPersistent(true);
        }
        return d;
    }

    /** 先用背包里同样的，手里那组留到最后，跑着不用停下来换。返回是不是用光了。 */
    private static boolean take(PlayerInventory inv, ItemStack hand) {
        ItemStack[] all = inv.getStorageContents();
        for (int i = 0; i < all.length; i++) {
            if (i != inv.getHeldItemSlot() && all[i] != null && all[i].isSimilar(hand)) {
                ItemStack left = all[i];
                left.setAmount(left.getAmount() - 1);
                inv.setItem(i, left.getAmount() > 0 ? left : null);
                return false;
            }
        }
        hand.setAmount(hand.getAmount() - 1);
        inv.setItemInMainHand(hand.getAmount() > 0 ? hand : null);
        return hand.getAmount() <= 0;
    }

    static String num(double v) {
        return v == Math.rint(v) ? String.format("%,d", (long) v) : String.format("%,.1f", v);
    }
}
