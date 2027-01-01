package pw.mc1800.sg.quest;

import net.kyori.adventure.key.Key;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.format.NamedTextColor;
import org.bukkit.Material;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;
import org.bukkit.inventory.meta.components.CustomModelDataComponent;

import java.util.List;

/** 任务总览的专属外观（gui.look: true）。图在材质包里，源码 sg-menu-caizhi；这里只写标题和标记。 */
final class Look {

    static final String BLANK = "kong";
    static final String LOCKED = "suo";
    static final String DONE = "wan";
    static final String CLAIM = "ling";
    static final String LIVE = "kai";

    private Look() {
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
