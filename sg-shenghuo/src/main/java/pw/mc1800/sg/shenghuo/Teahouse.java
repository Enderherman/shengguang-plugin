package pw.mc1800.sg.shenghuo;

import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerCommandPreprocessEvent;
import org.bukkit.event.player.PlayerTeleportEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/** 茶馆：牌桌是 3DGames 的，这里只管带人过去、开桌的小菜单，和不让人在茶馆外面乱摆桌子。 */
final class Teahouse implements Listener {

    /** 茶馆外面也能用的：离开、回桌、看规则。 */
    private static final Set<String> ANYWHERE = Set.of("leave", "resume", "rules", "ready", "move");

    private final ShenghuoPlugin plugin;

    Teahouse(ShenghuoPlugin plugin) {
        this.plugin = plugin;
    }

    private boolean inside(Player p) {
        return plugin.getConfig().getStringList("teahouse.area").stream().anyMatch(b -> Text.inside(b, p.getLocation()));
    }

    void open(Player p) {
        boolean ready = Bukkit.getPluginManager().isPluginEnabled("3DGames");
        Gui g = new Gui(p, "茶馆", "chaguan");
        List<String> about = new ArrayList<>();
        plugin.getConfig().getStringList("teahouse.about").forEach(s -> about.add("&f" + s));
        g.set(4, Material.FLOWER_POT, "&6&l桃源茶馆", about, null);
        boolean in = inside(p);
        g.set(20, Material.OAK_DOOR, "&a去茶馆", List.of(in ? "&7你已经在茶馆里了" : "&f点击传送到茶馆门口"), in ? null : t -> go(p));
        g.set(22, Material.CHERRY_PRESSURE_PLATE, "&e开一桌", List.of("&f选玩什么、几个人、加不加机器人。", "&f人不够可以加机器人陪练。", "", !ready ? "&c牌桌还没摆好" : in ? "&a点击开桌或加入" : "&c要先到茶馆里"), t -> {
            if (ready && in) {
                p.closeInventory();
                toTable(p);
                p.performCommand("3dgames menu");
            }
        });
        g.set(24, Material.BOOK, "&b怎么玩", plugin.getConfig().getStringList("teahouse.help"), null);
        g.set(40, Material.COMPASS, "&f回到我的牌桌", List.of("&f打到一半走开了，点这里回去。"), t -> {
            p.closeInventory();
            p.performCommand("3dgames resume");
        });
        g.open();
    }

    /** 站到最近的空桌位。已经坐着的、桌位都有人的就不动。 */
    private void toTable(Player p) {
        if (p.isInsideVehicle()) {
            return;
        }
        Location at = p.getLocation();
        Location best = null;
        for (String s : plugin.getConfig().getStringList("teahouse.tables")) {
            String[] v = s.trim().split("\\s+");
            Location l = new Location(p.getWorld(), Double.parseDouble(v[0]), Double.parseDouble(v[1]), Double.parseDouble(v[2]), at.getYaw(), at.getPitch());
            boolean taken = p.getWorld().getPlayers().stream().anyMatch(o -> o != p && o.getLocation().distanceSquared(l) < 9);
            if (!taken && (best == null || l.distanceSquared(at) < best.distanceSquared(at))) {
                best = l;
            }
        }
        if (best != null) {
            p.teleport(best, PlayerTeleportEvent.TeleportCause.PLUGIN);
        }
    }

    private void go(Player p) {
        Location l = plugin.location(plugin.getConfig().getString("teahouse.door", ""));
        p.closeInventory();
        if (l != null) {
            p.teleportAsync(l, PlayerTeleportEvent.TeleportCause.PLUGIN);
        }
    }

    @EventHandler(priority = EventPriority.LOWEST, ignoreCancelled = true)
    public void onCommand(PlayerCommandPreprocessEvent e) {
        String[] a = e.getMessage().substring(1).trim().toLowerCase(Locale.ROOT).split("\\s+");
        if (!a[0].equals("3dgames") && !a[0].endsWith(":3dgames")) {
            return;
        }
        if (!(a.length > 1 && ANYWHERE.contains(a[1])) && !inside(e.getPlayer()) && !e.getPlayer().hasPermission("sg.shenghuo.admin")) {
            e.setCancelled(true);
            e.getPlayer().sendMessage(Text.c("&6[茶馆] &f打牌下棋请到茶馆里，输入 &a/chaguan"));
        }
    }
}
