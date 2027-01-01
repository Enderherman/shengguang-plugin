package pw.mc1800.sg.quest;

import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import net.kyori.adventure.text.format.TextColor;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.inventory.meta.components.CustomModelDataComponent;

import java.util.List;
import java.util.Map;

/** 任务界面的专属外观（gui.look: true）。图在材质包里，源码 sg-menu-caizhi（总览 renwu.py，里面每一级 renwuli.py）；这里只写标题和标记。 */
final class Look {

    static final String BLANK = "kong";
    static final String LOCKED = "suo";
    static final String DONE = "wan";
    static final String CLAIM = "ling";
    static final String LIVE = "kai";

    // 里面几级界面的格子底色，顺序和 renwuli.py 的 plates() 一样；大写的是格子下面那块写着字的牌子
    private static final String PLATES = "lwzsLWZ";

    private Look() {
    }

    static boolean on() {
        return pw.mc1800.sg.look.Look.on();
    }

    /**
     * 里面几级界面开之前走这一步：换成带底图的标题，给固定按钮加标记。没开 gui.look 原样返回。
     * plates：哪一格垫什么底色（l 能领奖、w 做完、z 在做、s 没解锁；大写是写字的牌子）。底色画在标题里，不动物品，任务换图标不用出新包。
     */
    static Inventory dress(Player p, QuestPlugin.Holder h, Inventory inv, String title, String back, Map<Integer, Character> plates) {
        if (!on()) {
            return inv;
        }
        StringBuilder b = new StringBuilder("\ue2f0");
        for (int r = 0; r < inv.getSize() / 9; r++) {
            for (int c = 0; c < 9; c++) {
                int i = PLATES.indexOf(plates.getOrDefault(r * 9 + c, ' '));
                if (i < 0) {
                    b.append('\ue2f1');
                } else {
                    b.append((char) (0xe300 + i * 8 + r)).append('\ue2f0');
                }
            }
            b.append('\ue2f2');
        }
        b.append('\ue2f3');
        String text = QuestPlugin.strip(title);
        Component t = Component.translatable("sg.jm", text, Component.text(text), Component.empty().color(TextColor.color(0xfff3b8))
                .append(Component.translatable("sg." + back + ".tu").font(Key.key("sg", back)).color(NamedTextColor.WHITE))
                .append(Component.text(b.toString(), NamedTextColor.WHITE).font(Key.key("sg", "ge")))
                .append(Component.text(text)));
        Inventory out = Bukkit.createInventory(h, inv.getSize(), t);
        out.setContents(inv.getContents());
        h.inv = out;
        pw.mc1800.sg.look.Look.auto(p, out);
        if (p.hasResourcePack()) {   // 做没做完已经有底色，不用再发光
            for (ItemStack it : out.getContents()) {
                if (it != null && it.hasItemMeta()) {
                    ItemMeta m = it.getItemMeta();
                    m.setEnchantmentGlintOverride(false);
                    it.setItemMeta(m);
                }
            }
        }
        return out;
    }

    /** 直接指定用 renwuli.py 里的哪块牌子，给名字认不出来的按钮用。 */
    static ItemStack tile(ItemStack it, String name) {
        if (on()) {
            ItemMeta m = it.getItemMeta();
            CustomModelDataComponent c = m.getCustomModelDataComponent();
            c.setStrings(List.of("sg:gl:" + name));
            m.setCustomModelDataComponent(c);
            it.setItemMeta(m);
        }
        return it;
    }

    /** 装了材质包的人显示整张底图，没装的显示 plain 这行字；由客户端自己判断。 */
    static Component title(String plain) {
        return Component.translatable("sg.renwu", plain,
                Component.translatable("sg.renwu.tu").font(Key.key("sg", "renwu")).color(NamedTextColor.WHITE));
    }

    /** 标记写在 custom_model_data：第一个是哪个按钮，第二个是状态。 */
    static void mark(ItemStack it, String id, String state, boolean noGlow) {
        ItemMeta meta = it.getItemMeta();
        CustomModelDataComponent c = meta.getCustomModelDataComponent();
        c.setStrings(List.of("sg:rw_" + id, "sg:rw_" + state));
        meta.setCustomModelDataComponent(c);
        // 附魔书、经验瓶自带紫光，会把按钮染紫，一律关掉；做完一章的发光只对装了包的人关，没装包的人照旧
        if (noGlow || it.getType() == Material.ENCHANTED_BOOK || it.getType() == Material.EXPERIENCE_BOTTLE) {
            meta.setEnchantmentGlintOverride(false);
        }
        it.setItemMeta(meta);
    }
}
