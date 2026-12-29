package pw.mc1800.sg.lingdi;

import com.bekvon.bukkit.residence.Residence;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.luckperms.api.LuckPerms;
import net.luckperms.api.model.data.DataMutateResult;
import net.luckperms.api.model.user.User;
import net.luckperms.api.node.types.PermissionNode;
import net.milkbowl.vault.economy.Economy;
import org.bukkit.Bukkit;
import org.bukkit.entity.Player;
import org.bukkit.plugin.RegisteredServiceProvider;

/**
 * 用金币多买几块领地。买到的数量记成 LuckPerms 权限 residence.max.res.N（只在本服生效），
 * Residence 自己取「组默认」和「权限」里大的那个，所以不会让谁变少。
 */
final class Extra {

    private static final String PERM = "residence.max.res.";

    private final LingdiPlugin plugin;
    /** 正在存的人，存完之前不能再买。 */
    private final Set<UUID> busy = ConcurrentHashMap.newKeySet();

    Extra(LingdiPlugin plugin) {
        this.plugin = plugin;
    }

    private static <T> T service(Class<T> type) {
        RegisteredServiceProvider<T> r = Bukkit.getServicesManager().getRegistration(type);
        return r == null ? null : r.getProvider();
    }

    boolean ready() {
        return Bukkit.getPluginManager().isPluginEnabled("Vault") && Bukkit.getPluginManager().isPluginEnabled("LuckPerms")
                && service(Economy.class) != null && service(LuckPerms.class) != null;
    }

    int free() {
        return plugin.getConfig().getInt("extra.free");
    }

    List<Integer> prices() {
        return plugin.getConfig().getIntegerList("extra.prices");
    }

    int top() {
        return free() + prices().size();
    }

    /** 现在能有几块：Residence 算的，和已经买到的，取大的。 */
    int max(Player p) {
        int n = Residence.getInstance().getPlayerManager().getResidencePlayer(p).getMaxRes();
        for (int i = top(); i > n; i--) {
            if (p.hasPermission(PERM + i)) {
                return i;
            }
        }
        return n;
    }

    /** 下一块的价钱，-1 = 不能再买。 */
    int price(Player p) {
        int i = max(p) - free();
        return i < 0 || i >= prices().size() ? -1 : prices().get(i);
    }

    boolean refund(Player p, double money) {
        Economy eco = ready() ? service(Economy.class) : null;
        return eco != null && eco.depositPlayer(p, money).transactionSuccess();
    }

    static String money(int n) {
        return String.format("%,d", n);
    }

    void buy(Player p, int expect) {
        int price = price(p);
        if (price < 0) {
            Panel.say(p, "&c已经是最多 " + top() + " 块了");
            return;
        }
        if (price != expect) {
            Panel.say(p, "&c价钱变了，重新打开菜单再买");
            return;
        }
        if (!ready()) {
            Panel.say(p, "&c现在买不了，请告诉服主");
            return;
        }
        if (!busy.add(p.getUniqueId())) {
            Panel.say(p, "&e上一笔还在处理，等一下");
            return;
        }
        int to = max(p) + 1;
        Economy eco = service(Economy.class);
        LuckPerms lp = service(LuckPerms.class);
        User user = lp.getUserManager().getUser(p.getUniqueId());
        if (user == null || !eco.has(p, price) || !eco.withdrawPlayer(p, price).transactionSuccess()) {
            busy.remove(p.getUniqueId());
            Panel.say(p, user == null ? "&c没读到你的数据，重新进服再试" : "&c金币不够，需要 " + money(price) + "，你有 " + money((int) eco.getBalance(p)));
            return;
        }
        PermissionNode node = PermissionNode.builder(PERM + to).withContext("server", lp.getServerName()).build();
        DataMutateResult added = user.data().add(node);
        lp.getUserManager().saveUser(user).whenComplete((v, err) -> Bukkit.getScheduler().runTask(plugin, () -> {
            busy.remove(p.getUniqueId());
            if (err != null || !added.wasSuccessful()) {
                user.data().remove(node);
                eco.depositPlayer(p, price);
                plugin.getLogger().warning(p.getName() + " 买第 " + to + " 块领地没存上，已退 " + price + " 金币：" + (err != null ? err : added));
                Panel.say(p, "&c没买成，金币已经退给你，请告诉服主");
                return;
            }
            plugin.getLogger().info(p.getName() + " 花 " + price + " 金币，领地上限变成 " + to + " 块");
            if (p.isOnline()) {
                Panel.say(p, "&a买好了！&f你现在最多能有 &a" + to + " &f块领地，花了 " + money(price) + " 金币");
                ResPanel.list(p);
            }
        }));
    }
}
