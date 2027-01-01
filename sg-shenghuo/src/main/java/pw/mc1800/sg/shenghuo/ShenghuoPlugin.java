package pw.mc1800.sg.shenghuo;

import net.milkbowl.vault.economy.Economy;
import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.World;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.inventory.InventoryClickEvent;
import org.bukkit.event.inventory.InventoryDragEvent;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.plugin.Plugin;
import org.bukkit.plugin.java.JavaPlugin;
import pw.mc1800.sg.yaml.SafeYaml;

import java.io.File;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.logging.Level;

/** 桃源生活：四样玩法各管各的，modules 里关掉一样不影响别的。玩家的进度都在 data.yml，按 UUID 分。 */
public final class ShenghuoPlugin extends JavaPlugin implements Listener {

    private YamlConfiguration data;
    private Economy economy;
    private Prices prices;
    private Land land;
    private final Map<String, Group> groups = new HashMap<>();
    private Fleet fleet;
    private Guests guests;
    private Pets pets;
    private Teahouse teahouse;
    private boolean dirty;
    private int tick;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        var rsp = getServer().getServicesManager().getRegistration(Economy.class);
        economy = rsp == null ? null : rsp.getProvider();
        data = SafeYaml.load(new File(getDataFolder(), "data.yml"), getLogger());
        land = new Land(this);
        load();
        var pm = getServer().getPluginManager();
        pm.registerEvents(this, this);
        pm.registerEvents(guests, this);
        pm.registerEvents(pets, this);
        pm.registerEvents(teahouse, this);
        if (pm.isPluginEnabled("AuraSkills")) {
            pm.registerEvents(new AuraHook(this), this);
        }
        getServer().getScheduler().runTaskTimer(this, this::second, 60, 20);
        getServer().getScheduler().runTaskTimer(this, pets::follow, 60, 10);
        getLogger().info("航线 " + fleet.size() + " 条，常客 " + guests.size() + " 位，小伙伴 " + pets.size() + " 种");
    }

    private void load() {
        prices = new Prices(this);
        groups.clear();
        ConfigurationSection g = getConfig().getConfigurationSection("groups");
        for (String id : g == null ? List.<String>of() : List.copyOf(g.getKeys(false))) {
            List<String> items = g.getStringList(id + ".items");
            items.stream().filter(m -> !m.contains(":") && Material.getMaterial(m) == null).forEach(m -> getLogger().warning("groups." + id + " 里没有这种东西：" + m));
            groups.put(id, new Group(id, g.getString(id + ".name", id), material(g.getString(id + ".icon")), new HashSet<>(items), g.getStringList(id + ".text")));
        }
        if (fleet == null) {
            fleet = new Fleet(this);
            guests = new Guests(this);
            pets = new Pets(this);
            teahouse = new Teahouse(this);
        }
        fleet.load();
        guests.load();
        pets.load();
    }

    @Override
    public void onDisable() {
        for (Player p : Bukkit.getOnlinePlayers()) {
            if (p.getOpenInventory().getTopInventory().getHolder(false) instanceof Gui) {
                p.closeInventory();
            }
            if (pets != null) {
                pets.hide(p);
            }
        }
        if (guests != null) {
            guests.clear();
        }
        if (data != null && dirty) {
            save();
        }
    }

    Material material(String name) {
        Material m = name == null ? null : Material.getMaterial(name);
        if (m == null) {
            getLogger().warning("配置里的物品写错了：" + name);
        }
        return m == null ? Material.PAPER : m;
    }

    Prices prices() {
        return prices;
    }

    Land land() {
        return land;
    }

    Pets pets() {
        return pets;
    }

    Fleet fleet() {
        return fleet;
    }

    Group group(String id) {
        return groups.get(id);
    }

    boolean on(String module) {
        return getConfig().getBoolean("modules." + module, true);
    }

    /** 这个玩家某一样玩法的存档，没有就新建。 */
    ConfigurationSection data(UUID id, String module) {
        String path = "players." + id + "." + module;
        ConfigurationSection s = data.getConfigurationSection(path);
        return s == null ? data.createSection(path) : s;
    }

    /** 不属于某个人的存档。 */
    ConfigurationSection shared(String module) {
        ConfigurationSection s = data.getConfigurationSection(module);
        return s == null ? data.createSection(module) : s;
    }

    void dirty() {
        dirty = true;
    }

    void save() {
        try {
            SafeYaml.save(data, new File(getDataFolder(), "data.yml"));
            dirty = false;
        } catch (IOException e) {
            dirty = true;
            getLogger().log(Level.SEVERE, "data.yml 存不下去", e);
        }
    }

    boolean pay(Player p, double money) {
        return economy != null && economy.has(p, money) && economy.withdrawPlayer(p, money).transactionSuccess();
    }

    void earn(Player p, double money) {
        if (money > 0 && (economy == null || !economy.depositPlayer(p, money).transactionSuccess())) {
            getLogger().warning("金币没发出去：" + p.getName() + " " + money);
        }
    }

    void run(Player p, List<String> commands) {
        commands.forEach(c -> Bukkit.dispatchCommand(Bukkit.getConsoleSender(), c.replace("{player}", p.getName())));
    }

    /** 给东西，背包放不下的掉在脚边，只有本人能捡。 */
    void give(Player p, ItemStack it) {
        for (ItemStack rest : p.getInventory().addItem(it).values()) {
            p.getWorld().dropItem(p.getLocation(), rest).setOwner(p.getUniqueId());
        }
    }

    /** 0 = 能用；1 = 楼还没盖好；2 = 盖好了，自己还没交够。没装共建插件当作能用。 */
    int building(Player p, String id) {
        Plugin t = getServer().getPluginManager().getPlugin("SG-Taoyuan");
        if (id == null || id.isEmpty() || t == null || !t.isEnabled()) {
            return 0;
        }
        try {
            if (!(Boolean) t.getClass().getMethod("opened", String.class).invoke(t, id)) {
                return 1;
            }
            return (Boolean) t.getClass().getMethod("allowed", UUID.class, String.class).invoke(t, p.getUniqueId(), id) ? 0 : 2;
        } catch (ReflectiveOperationException e) {
            getLogger().warning("问不到共建进度，先当没盖好：" + e);
            return 1;
        }
    }

    /** x y z 朝向，可以在前面加世界名。 */
    Location location(String s) {
        String[] a = s == null ? new String[0] : s.trim().split("\\s+");
        int n = a.length > 0 && a[0].matches("-?[\\d.]+") ? 0 : 1;
        World w = a.length < 3 + n ? null : Bukkit.getWorld(n == 1 ? a[0] : getConfig().getString("world", "zhucheng"));
        return w == null ? null : new Location(w, Double.parseDouble(a[n]), Double.parseDouble(a[n + 1]), Double.parseDouble(a[n + 2]), a.length > n + 3 ? Float.parseFloat(a[n + 3]) : 0, 0);
    }

    private void second() {
        tick++;
        for (Player p : Bukkit.getOnlinePlayers()) {
            if (on("fleet")) {
                fleet.second(p);
            }
            pets.second(p);
        }
        if (on("guests")) {
            guests.second(tick);
        }
        if (dirty && tick % 30 == 0) {
            save();
        }
    }

    @EventHandler
    public void onJoin(PlayerJoinEvent e) {
        pets.joined(e.getPlayer());
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        pets.hide(e.getPlayer());
        guests.left(e.getPlayer().getUniqueId());
        fleet.left(e.getPlayer().getUniqueId());
    }

    @EventHandler
    public void onClick(InventoryClickEvent e) {
        if (!(e.getInventory().getHolder(false) instanceof Gui g)) {
            return;
        }
        e.setCancelled(true);
        var act = e.getClickedInventory() == g.inv ? g.acts.get(e.getSlot()) : null;
        if (act != null) {
            act.accept(e.getClick());
        }
    }

    @EventHandler
    public void onDrag(InventoryDragEvent e) {
        if (e.getInventory().getHolder(false) instanceof Gui) {
            e.setCancelled(true);
        }
    }

    @Override
    public boolean onCommand(CommandSender s, Command cmd, String label, String[] a) {
        if (cmd.getName().equals("sgshenghuo")) {
            return admin(s, a);
        }
        if (!(s instanceof Player p)) {
            s.sendMessage("要在游戏里用");
            return true;
        }
        String module = Map.of("shangdui", "fleet", "chaguan", "teahouse", "laike", "guests", "huoban", "pets").get(cmd.getName());
        if (!on(module)) {
            p.sendMessage(Text.c("&c这个玩法暂时没开。"));
            return true;
        }
        switch (module) {
            case "fleet" -> fleet.open(p);
            case "teahouse" -> teahouse.open(p);
            case "guests" -> guests.open(p);
            default -> pets.command(p, a);
        }
        return true;
    }

    /** 测试和补东西用：reload / back 玩家（船马上回来）/ guest 玩家 [客人]（马上来一位）/ pet 玩家 编号 / petxp 玩家 数量 / heart 玩家 客人 数量。 */
    private boolean admin(CommandSender s, String[] a) {
        String what = a.length == 0 ? "" : a[0];
        if (what.equals("reload")) {
            reloadConfig();
            load();
            s.sendMessage("重载好了");
            return true;
        }
        Player p = a.length > 1 ? Bukkit.getPlayerExact(a[1]) : null;
        if (p == null) {
            s.sendMessage("sgshenghuo reload | back 玩家 | guest 玩家 [客人] | heart 玩家 客人 数量 | pet 玩家 编号 | petxp 玩家 数量（玩家要在线）");
            return true;
        }
        switch (what) {
            case "back" -> fleet.hurry(p);
            case "guest" -> guests.arrive(p, a.length > 2 ? a[2] : null);
            case "heart" -> guests.love(p, a[2], Integer.parseInt(a[3]));
            case "pet" -> pets.unlock(p, a[2]);
            case "petxp" -> pets.gain(p, null, Double.parseDouble(a[2]));
            default -> {
                s.sendMessage("没有这个子指令");
                return true;
            }
        }
        s.sendMessage("好了");
        return true;
    }

    @Override
    public List<String> onTabComplete(CommandSender s, Command cmd, String label, String[] a) {
        if (cmd.getName().equals("sgshenghuo") && a.length == 1) {
            return List.of("reload", "back", "guest", "heart", "pet", "petxp");
        }
        return cmd.getName().equals("sgshenghuo") ? null : new ArrayList<>();
    }
}
