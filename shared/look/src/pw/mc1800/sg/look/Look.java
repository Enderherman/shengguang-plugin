package pw.mc1800.sg.look;

import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextColor;
import net.kyori.adventure.text.serializer.plain.PlainTextComponentSerializer;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.inventory.meta.components.CustomModelDataComponent;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 常用二级界面的专属外观（config.yml 的 gui.look: true 才开）。图在材质包里，源码 sg-menu-caizhi 的 jiemian.py、guanli.py；
 * 这里只写标题和物品上的标记，物品种类、名字、说明都不变，没装材质包的人看到的和原来一样。
 */
public final class Look {

    private static final TextColor GOLD = TextColor.color(0xfff3b8);

    /** 会整片发光的按钮：图上已经看得出状态，装了包的人不用再罩一层紫光。 */
    private static final Set<Material> NO_GLOW = Set.of(Material.NETHER_STAR, Material.CHEST, Material.EMERALD, Material.LIME_DYE, Material.ENDER_EYE, Material.ENCHANTED_BOOK);

    private Look() {
    }

    /** 这个插件的 config.yml 开没开 gui.look。 */
    public static boolean on() {
        return JavaPlugin.getProvidingPlugin(Look.class).getConfig().getBoolean("gui.look", false);
    }

    /** 开了就换成带底图的标题，没开原样返回；字用原来标题的字。 */
    public static Component title(Component plain, String back) {
        return on() ? title(plain, back, PlainTextComponentSerializer.plainText().serialize(plain)) : plain;
    }

    /**
     * 按钮很多、名字又是现拼的界面用：标记直接取按钮名字的第一段（「我的地皮 3 / 7」取「我的地皮」），
     * 材质包里没有的名字就还是原版物品；没写名字的玻璃片当空格。没开 gui.look 什么都不做。
     */
    public static void auto(Player p, Inventory inv) {
        auto(p, inv, 0, inv.getSize());
    }

    /** 只管 from~to（不含 to）：别的格子放着玩家自己的东西时用。 */
    public static void auto(Player p, Inventory inv, int from, int to) {
        if (!on()) {
            return;
        }
        for (int i = from; i < to; i++) {
            ItemStack it = inv.getItem(i);
            if (it == null || !it.hasItemMeta()) {
                continue;
            }
            ItemMeta meta = it.getItemMeta();
            CustomModelDataComponent c = meta.getCustomModelDataComponent();
            if (!c.getStrings().isEmpty() && c.getStrings().getFirst().startsWith("sg:gl:")) {   // mark 过的：图上看得出状态，不用再发光
                if (p.hasResourcePack()) {
                    meta.setEnchantmentGlintOverride(false);
                    it.setItemMeta(meta);
                    inv.setItem(i, it);
                }
                continue;
            }
            if (!meta.hasDisplayName() || !c.getStrings().isEmpty()) {
                continue;
            }
            String key = key(PlainTextComponentSerializer.plainText().serialize(meta.displayName()));
            if (key.isEmpty() && !it.getType().name().endsWith("_STAINED_GLASS_PANE")) {
                continue;
            }
            c.setStrings(List.of(key.isEmpty() ? "sg:jm_kong" : "sg:gl:" + key));
            meta.setCustomModelDataComponent(c);
            if (NO_GLOW.contains(it.getType()) && p.hasResourcePack()) {
                meta.setEnchantmentGlintOverride(false);
            }
            it.setItemMeta(meta);
            inv.setItem(i, it);
        }
    }

    /** 名字会变、或者同一种东西要分状态的，直接指定标记：「锁」「亮」这些，在 auto 之前打。没开就原样返回。 */
    public static ItemStack mark(ItemStack it, String name) {
        if (on()) {
            it.editMeta(m -> {
                CustomModelDataComponent c = m.getCustomModelDataComponent();
                c.setStrings(List.of("sg:gl:" + name));
                m.setCustomModelDataComponent(c);
            });
        }
        return it;
    }

    private static String key(String name) {
        String s = name.replaceFirst("^[✔✘▶★ ]+", "").strip();
        return s.startsWith("一键：") ? s : s.split("[ ：]", 2)[0];
    }

    /**
     * 材质包里 sg.jm 写的是 %2$s，没装包的用备用的 %1$s，由客户端自己选。
     *
     * @param plain 原来的标题
     * @param back  底图名（jiemian.py 的 BACK）
     * @param text  底图左上角写的字，写在左边：右上角有 JEI 的按钮
     */
    public static Component title(Component plain, String back, String text) {
        Component tu = Component.translatable("sg." + back + ".tu").font(Key.key("sg", back)).color(NamedTextColor.WHITE);
        return Component.translatable("sg.jm", "%1$s", plain,
                Component.empty().append(tu).append(Component.text(text, GOLD)));
    }

    /**
     * 给 from~to（不含 to）的格子打标记：marks 里有的按钮照写，「!」开头的是正在看的页签；剩下的玻璃片都当空格，不画。
     * 商品格子别传进来，商店里也卖染色玻璃板。
     */
    public static void dress(Player p, Inventory inv, int from, int to, Map<Integer, String> marks) {
        for (int i = from; i < to; i++) {
            ItemStack it = inv.getItem(i);
            if (it == null || it.getType().isAir()) {
                continue;
            }
            String id = marks.get(i);
            if (id == null) {
                if (!it.getType().name().endsWith("_STAINED_GLASS_PANE")) {
                    continue;
                }
                id = "kong";
            }
            boolean on = id.startsWith("!");
            ItemMeta meta = it.getItemMeta();
            CustomModelDataComponent c = meta.getCustomModelDataComponent();
            c.setStrings(on ? List.of("sg:jm_" + id.substring(1), "sg:jm_xuan") : List.of("sg:jm_" + id));
            meta.setCustomModelDataComponent(c);
            if (on && p.hasResourcePack()) {
                meta.setEnchantmentGlintOverride(false);   // 图上已经有白金边；没装包的人照旧发光
            }
            it.setItemMeta(meta);
            inv.setItem(i, it);
        }
    }
}
