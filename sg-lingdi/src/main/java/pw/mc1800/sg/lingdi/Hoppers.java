package pw.mc1800.sg.lingdi;

import com.bekvon.bukkit.residence.Residence;
import com.bekvon.bukkit.residence.protection.ClaimedResidence;
import com.bekvon.bukkit.residence.protection.CuboidArea;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import org.bukkit.Bukkit;
import org.bukkit.Chunk;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.block.Block;
import org.bukkit.block.BlockState;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.BlockPlaceEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.world.ChunkUnloadEvent;

/**
 * 领地漏斗上限：整块领地共用一个总数，按面积给，越大涨得越慢；没圈的野地每区块一个固定数。
 * 只拦新放的，已经放下的不动。
 *
 * <p>加载着的区块现数；没加载的用上次卸载时记下的位置。开服后还没见过的区块，等有人放漏斗或看菜单时
 * 在后台慢慢读一遍，读完之前先按已经数到的算。
 */
final class Hoppers implements Listener {

    /** 一个区块；坐标是区块坐标。 */
    private record Key(UUID world, int x, int z) {
    }

    /** 数到的漏斗。sure = 整块领地的区块都数过了。 */
    record Count(int used, int max, boolean sure) {
    }

    private final LingdiPlugin plugin;
    /** 没加载的区块里漏斗的位置，每三个数一个：x、y、z。 */
    private final Map<Key, int[]> seen = new HashMap<>();
    private final ArrayDeque<Key> queue = new ArrayDeque<>();
    private final Set<Key> queued = new HashSet<>();
    private final Map<UUID, Long> told = new HashMap<>();

    Hoppers(LingdiPlugin plugin) {
        this.plugin = plugin;
    }

    void start() {
        Bukkit.getScheduler().runTaskTimer(plugin, this::readOne, 40, 2);
    }

    boolean on(World w) {
        return w != null && plugin.getConfig().getStringList("hopper.worlds").contains(w.getName());
    }

    // ---------------------------------------------------------------- 上限

    /** 起步 + 系数 ×（面积 − 起步面积）的若干次方，向下取整，不超过封顶。 */
    static int limit(long area, int base, int baseArea, double factor, double power, int max) {
        double more = factor * Math.pow(Math.max(0, area - baseArea), power);
        return (int) Math.min(max, Math.floor(base + more));
    }

    int limit(ClaimedResidence r) {
        var c = plugin.getConfig();
        long area = 0;
        for (CuboidArea a : r.getAreaArray()) {
            area += (long) a.getXSize() * a.getZSize();
        }
        return limit(area, c.getInt("hopper.base"), c.getInt("hopper.base-area"), c.getDouble("hopper.factor"),
                c.getDouble("hopper.power"), c.getInt("hopper.max"));
    }

    int base() {
        return plugin.getConfig().getInt("hopper.base");
    }

    int cap() {
        return plugin.getConfig().getInt("hopper.max");
    }

    // ---------------------------------------------------------------- 数

    Count count(ClaimedResidence r) {
        return count(r, null);
    }

    /** skip = 正在放的这一个，不算进去。 */
    private Count count(ClaimedResidence r, Block skip) {
        World w = Bukkit.getWorld(r.getWorldName());
        int max = limit(r);
        if (w == null) {
            return new Count(0, max, true);
        }
        CuboidArea[] areas = r.getAreaArray();
        Set<Key> chunks = new HashSet<>();
        for (CuboidArea a : areas) {
            for (int x = a.getLowVector().getBlockX() >> 4; x <= a.getHighVector().getBlockX() >> 4; x++) {
                for (int z = a.getLowVector().getBlockZ() >> 4; z <= a.getHighVector().getBlockZ() >> 4; z++) {
                    chunks.add(new Key(w.getUID(), x, z));
                }
            }
        }
        int n = 0;
        boolean sure = true;
        for (Key k : chunks) {
            int[] at = w.isChunkLoaded(k.x, k.z) ? positions(w.getChunkAt(k.x, k.z)) : seen.get(k);
            if (at == null) {
                sure = false;
                if (queued.add(k)) {
                    queue.add(k);
                }
                continue;
            }
            for (int i = 0; i < at.length; i += 3) {
                if (!same(skip, at, i) && inside(areas, at[i], at[i + 1], at[i + 2])) {
                    n++;
                }
            }
        }
        return new Count(n, max, sure);
    }

    private static boolean same(Block b, int[] at, int i) {
        return b != null && b.getX() == at[i] && b.getY() == at[i + 1] && b.getZ() == at[i + 2];
    }

    private static boolean inside(CuboidArea[] areas, int x, int y, int z) {
        for (CuboidArea a : areas) {
            var lo = a.getLowVector();
            var hi = a.getHighVector();
            if (x >= lo.getBlockX() && x <= hi.getBlockX() && y >= lo.getBlockY() && y <= hi.getBlockY()
                    && z >= lo.getBlockZ() && z <= hi.getBlockZ()) {
                return true;
            }
        }
        return false;
    }

    private static int[] positions(Chunk c) {
        Collection<BlockState> all = c.getTileEntities(b -> b.getType() == Material.HOPPER, false);
        int[] at = new int[all.size() * 3];
        int i = 0;
        for (BlockState s : all) {
            at[i++] = s.getX();
            at[i++] = s.getY();
            at[i++] = s.getZ();
        }
        return at;
    }

    /** 每 2 刻最多读一个没见过的区块；没生成过的地方不会去生成。 */
    private void readOne() {
        Key k = queue.poll();
        if (k == null) {
            return;
        }
        World w = Bukkit.getWorld(k.world);
        if (w == null || seen.containsKey(k)) {
            queued.remove(k);
            return;
        }
        w.getChunkAtAsync(k.x, k.z, false).whenComplete((c, err) -> {
            queued.remove(k);
            if (err != null) {
                plugin.getLogger().warning("数漏斗时读区块 " + w.getName() + " " + k.x + "," + k.z + " 失败：" + err);
            } else {
                seen.put(k, c == null ? new int[0] : positions(c));
            }
        });
    }

    @EventHandler(priority = EventPriority.MONITOR)
    public void onUnload(ChunkUnloadEvent e) {
        if (on(e.getWorld())) {
            Chunk c = e.getChunk();
            seen.put(new Key(e.getWorld().getUID(), c.getX(), c.getZ()), positions(c));
        }
    }

    // ---------------------------------------------------------------- 放

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onPlace(BlockPlaceEvent e) {
        Block b = e.getBlockPlaced();
        Player p = e.getPlayer();
        if (b.getType() != Material.HOPPER || !on(b.getWorld()) || p.hasPermission("sglingdi.hopper.bypass")) {
            return;
        }
        ClaimedResidence r = Residence.getInstance().getResidenceManager().getByLoc(b.getLocation());
        if (r == null) {
            int max = plugin.getConfig().getInt("hopper.wild-chunk");
            if (wild(b) >= max) {
                e.setCancelled(true);
                tell(p, "&c放不下了：没圈的野地，每个区块（16×16）最多 " + max + " 个漏斗。圈成领地能放更多，输入 &e/ldgl");
            }
            return;
        }
        // 子领地算进主领地
        r = r.getTopParent();
        Count c = count(r, b);
        if (c.used >= c.max) {
            e.setCancelled(true);
            tell(p, "&c放不下了：领地「" + r.getResidenceName() + "」的漏斗已用 " + c.used + " / " + c.max + "。"
                    + (c.max < cap() ? "领地越大能放的越多，也可以先拆掉一些" : "已经是最高上限，要先拆掉一些"));
        } else if (c.used + 1 == c.max) {
            tell(p, "&e领地「" + r.getResidenceName() + "」的漏斗放满了：" + c.max + " / " + c.max);
        }
    }

    /** 这个区块里没圈的漏斗，不算正在放的。 */
    private int wild(Block b) {
        int[] at = positions(b.getChunk());
        var rm = Residence.getInstance().getResidenceManager();
        int n = 0;
        for (int i = 0; i < at.length; i += 3) {
            if (!same(b, at, i) && rm.getByLoc(b.getWorld().getBlockAt(at[i], at[i + 1], at[i + 2]).getLocation()) == null) {
                n++;
            }
        }
        return n;
    }

    /** 按住右键会连着触发，同一个人 2 秒只说一次。 */
    private void tell(Player p, String s) {
        long now = System.currentTimeMillis();
        Long last = told.get(p.getUniqueId());
        if (last == null || now - last > 2000) {
            told.put(p.getUniqueId(), now);
            p.sendMessage(Panel.text("&6[领地] &f" + s));
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        told.remove(e.getPlayer().getUniqueId());
    }

    // ---------------------------------------------------------------- 菜单

    /** 菜单里的一行，不限的世界返回空。 */
    List<String> line(ClaimedResidence r) {
        if (!on(Bukkit.getWorld(r.getWorldName()))) {
            return List.of();
        }
        Count c = count(r);
        String color = c.used >= c.max ? "&c" : c.used * 10 >= c.max * 9 ? "&e" : "&f";
        List<String> l = new ArrayList<>();
        l.add("&7漏斗：" + color + c.used + " / " + c.max + (c.sure ? "" : " &7（还在数，过一会儿重开）"));
        return l;
    }
}
