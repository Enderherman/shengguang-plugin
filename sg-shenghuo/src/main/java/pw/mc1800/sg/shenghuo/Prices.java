package pw.mc1800.sg.shenghuo;

import org.bukkit.Material;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.YamlConfiguration;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataType;
import org.bukkit.NamespacedKey;

import java.io.File;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** 东西值多少：直接读 SG-Shop 的 recycle.yml，回收价改了这里跟着变。表里没有的，看自己 config 的 prices。 */
final class Prices {

    private static final NamespacedKey TAOYUAN = new NamespacedKey("sg-taoyuan", "item");

    private final Map<String, Double> price = new HashMap<>();

    Prices(ShenghuoPlugin plugin) {
        File f = new File(plugin.getDataFolder().getParentFile(), "SG-Shop/recycle.yml");
        if (f.isFile()) {
            read(YamlConfiguration.loadConfiguration(f).getConfigurationSection("groups"));
        }
        int n = price.size();
        ConfigurationSection own = plugin.getConfig().getConfigurationSection("prices");
        if (own != null) {
            own.getKeys(false).forEach(k -> price.putIfAbsent(k, own.getDouble(k)));
        }
        plugin.getLogger().info("读到 " + n + " 种回收价" + (n == 0 ? "（没找到 SG-Shop 的 recycle.yml，用自己的表）" : ""));
    }

    private void read(ConfigurationSection groups) {
        for (String id : groups == null ? List.<String>of() : List.copyOf(groups.getKeys(false))) {
            ConfigurationSection g = groups.getConfigurationSection(id);
            double one = g.getDouble("price") / Math.max(1, g.getDouble("unit", 1));
            ConfigurationSection ms = g.getConfigurationSection("materials");
            for (String m : ms == null ? List.<String>of() : List.copyOf(ms.getKeys(false))) {
                double count = ms.isConfigurationSection(m) ? ms.getDouble(m + ".count", 1) * ms.getDouble(m + ".price-mult", 1) : ms.getDouble(m);
                price.put(m, one * count);
            }
        }
    }

    double of(String id) {
        return price.getOrDefault(id.startsWith("good:") ? id.substring(5) : id, 0.0);
    }

    /** 没改过名、没附魔的原版物品返回材质名；桃源的菜和优质作物返回 dish:、good: 开头的名字；别的返回 null，不收。 */
    static String id(ItemStack it) {
        if (it == null || it.isEmpty()) {
            return null;
        }
        if (!it.hasItemMeta()) {
            return it.getType().name();
        }
        return it.getItemMeta().getPersistentDataContainer().get(TAOYUAN, PersistentDataType.STRING);
    }

    static Material material(String id) {
        Material m = Material.getMaterial(id);
        return m == null ? Material.PAPER : m;
    }
}
