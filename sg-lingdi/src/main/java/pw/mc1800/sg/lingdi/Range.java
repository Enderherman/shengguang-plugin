package pw.mc1800.sg.lingdi;

import com.bekvon.bukkit.residence.Residence;
import com.bekvon.bukkit.residence.event.CancellableResidencePlayerEvent;
import com.bekvon.bukkit.residence.event.ResidenceAreaAddEvent;
import com.bekvon.bukkit.residence.event.ResidenceCreationEvent;
import com.bekvon.bukkit.residence.event.ResidenceSizeChangeEvent;
import com.bekvon.bukkit.residence.protection.CuboidArea;
import org.bukkit.World;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;

/** 圈地范围：领地世界里 x、z 都要在 -max 到 max 之内。只管圈地和扩大，不拦走路，范围外已有的领地不动。 */
final class Range implements Listener {

    private final LingdiPlugin plugin;

    Range(LingdiPlugin plugin) {
        this.plugin = plugin;
    }

    int max() {
        return plugin.getConfig().getInt("claim.max-coordinate");
    }

    private boolean on(World w) {
        return max() > 0 && w != null && plugin.getConfig().getStringList("claim.worlds").contains(w.getName());
    }

    /** 这一格在不能圈地的地方。 */
    boolean outside(World w, int x, int z) {
        return on(w) && (Math.abs(x) > max() || Math.abs(z) > max());
    }

    private boolean outside(CuboidArea a) {
        var lo = a.getLowLocation();
        var hi = a.getHighLocation();
        return outside(lo.getWorld(), lo.getBlockX(), lo.getBlockZ()) || outside(lo.getWorld(), hi.getBlockX(), hi.getBlockZ());
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onCreate(ResidenceCreationEvent e) {
        check(e, e.getPhysicalArea());
    }

    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onAdd(ResidenceAreaAddEvent e) {
        check(e, e.getPhysicalArea());
    }

    /** 范围外的老领地可以缩小，不能再往外扩。 */
    @EventHandler(priority = EventPriority.HIGH, ignoreCancelled = true)
    public void onResize(ResidenceSizeChangeEvent e) {
        var was = e.getOldArea();
        var now = e.getNewArea();
        boolean grows = now.getLowVector().getBlockX() < was.getLowVector().getBlockX()
                || now.getLowVector().getBlockZ() < was.getLowVector().getBlockZ()
                || now.getHighVector().getBlockX() > was.getHighVector().getBlockX()
                || now.getHighVector().getBlockZ() > was.getHighVector().getBlockZ();
        if (grows && check(e, now)) {
            refund(e, was, now);
        }
    }

    /** Residence 扩大时先扣钱再问能不能扩，拦下来它不退，这里照它的算法退回去。用 /resadmin 的人没被扣过，不退。 */
    private void refund(ResidenceSizeChangeEvent e, CuboidArea was, CuboidArea now) {
        Player p = e.getPlayer();
        var cfg = Residence.getInstance().getConfigManager();
        if (p == null || p.hasPermission("residence.admin") || e.getResidence().getParent() != null || !cfg.enableEconomy() || !cfg.isChargeOnExpansion()) {
            return;
        }
        var group = Residence.getInstance().getPlayerManager().getResidencePlayer(p).getGroup();
        double paid = now.getCost(group) - was.getCost(group);
        if (paid > 0 && LingdiPlugin.extra().refund(p, paid)) {
            Panel.say(p, "&f刚才扣的 " + Extra.money((int) paid) + " 金币已经退给你");
        }
    }

    /** 拦下来了返回 true。 */
    private boolean check(CancellableResidencePlayerEvent e, CuboidArea a) {
        if (a == null || !outside(a)) {
            return false;
        }
        e.setCancelled(true);
        Player p = e.getPlayer();
        if (p != null) {
            Panel.say(p, "&c这里太远，圈不了。&f领地只能圈在 x、z 都在 &e-" + max() + " 到 " + max() + " &f之间的地方，你选的是 x "
                    + a.getLowVector().getBlockX() + "~" + a.getHighVector().getBlockX() + "，z "
                    + a.getLowVector().getBlockZ() + "~" + a.getHighVector().getBlockZ());
        }
        return true;
    }
}
