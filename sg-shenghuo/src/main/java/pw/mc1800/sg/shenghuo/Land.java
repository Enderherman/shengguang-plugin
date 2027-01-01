package pw.mc1800.sg.shenghuo;

import org.bukkit.Location;
import org.bukkit.entity.Player;
import org.bukkit.plugin.Plugin;

import java.lang.reflect.Method;
import java.util.UUID;
import java.util.logging.Level;

/** 这里是不是玩家自己的家：Residence 领地看主人，PlotSquared 地皮看主人或成员。用反射，两个插件都可以没有。 */
final class Land {

    private final ShenghuoPlugin plugin;
    private Object manager;
    private Method byLoc;
    private Method owner;
    private Method plotAt;
    private Method area;
    private Method ownedPlot;
    private Method added;
    private boolean warned;

    Land(ShenghuoPlugin plugin) {
        this.plugin = plugin;
        try {
            Plugin res = plugin.getServer().getPluginManager().getPlugin("Residence");
            if (res != null && res.isEnabled()) {
                ClassLoader cl = res.getClass().getClassLoader();
                String base = "com.bekvon.bukkit.residence.";
                Class<?> claimed = Class.forName(base + "protection.ClaimedResidence", true, cl);
                byLoc = Class.forName(base + "api.ResidenceInterface", true, cl).getMethod("getByLoc", Location.class);
                owner = claimed.getMethod("isOwner", UUID.class);
                manager = Class.forName(base + "api.ResidenceApi", true, cl).getMethod("getResidenceManager").invoke(null);
            }
            Plugin plots = plugin.getServer().getPluginManager().getPlugin("PlotSquared");
            if (plots != null && plots.isEnabled()) {
                ClassLoader cl = plots.getClass().getClassLoader();
                Class<?> loc = Class.forName("com.plotsquared.core.location.Location", true, cl);
                plotAt = loc.getMethod("at", String.class, int.class, int.class, int.class);
                area = loc.getMethod("getPlotArea");
                ownedPlot = loc.getMethod("getOwnedPlot");
                added = Class.forName("com.plotsquared.core.plot.Plot", true, cl).getMethod("isAdded", UUID.class);
            }
        } catch (ReflectiveOperationException | LinkageError e) {
            plugin.getLogger().log(Level.WARNING, "接不上领地或地皮插件，来客认不出哪里是家", e);
        }
    }

    /** 两个插件都没装（测试服）时，哪里都算家。 */
    boolean home(Player p) {
        Location l = p.getLocation();
        try {
            if (manager != null) {
                Object r = byLoc.invoke(manager, l);
                if (r != null) {
                    return Boolean.TRUE.equals(owner.invoke(r, p.getUniqueId()));
                }
            }
            if (added != null) {
                Object at = plotAt.invoke(null, l.getWorld().getName(), l.getBlockX(), l.getBlockY(), l.getBlockZ());
                if (area.invoke(at) != null) {
                    Object plot = ownedPlot.invoke(at);
                    return plot != null && Boolean.TRUE.equals(added.invoke(plot, p.getUniqueId()));
                }
            }
            return manager == null && added == null;
        } catch (ReflectiveOperationException | RuntimeException e) {
            if (!warned) {
                warned = true;
                plugin.getLogger().log(Level.WARNING, "查领地出错，这次按不在家算（之后同样的错不再提示）", e);
            }
            return false;
        }
    }
}
