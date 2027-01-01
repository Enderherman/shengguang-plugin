package pw.mc1800.sg.look;

import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextColor;
import org.bukkit.entity.Player;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.inventory.meta.components.CustomModelDataComponent;

import java.util.List;
import java.util.Map;

/**
 * 常用二级界面的专属外观（config.yml 的 gui.look: true 才开）。图在材质包里，源码 sg-menu-caizhi/jiemian.py；
 * 这里只写标题和物品上的标记，物品种类、名字、说明都不变，没装材质包的人看到的和原来一样。
 */
public final class Look {

    private static final TextColor GOLD = TextColor.color(0xfff3b8);

    private Look() {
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
