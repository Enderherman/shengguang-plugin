package pw.mc1800.sg.shenghuo;

import net.kyori.adventure.text.Component;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.event.inventory.ClickType;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemStack;
import pw.mc1800.sg.look.Look;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/** 自己的界面：每个格子点下去干什么记在 acts 里。标题和按钮的外观交给 Look（gui.look 开了才有）。 */
final class Gui implements InventoryHolder {

    final Map<Integer, Consumer<ClickType>> acts = new HashMap<>();
    final Inventory inv;
    private final Player player;

    Gui(Player player, String title, String back) {
        this.player = player;
        inv = Bukkit.createInventory(this, 54, Look.title(Text.c("&8" + title), back));
        ItemStack pane = Text.icon(Material.PINK_STAINED_GLASS_PANE, Component.text(" "), List.of(), false);
        for (int i = 0; i < 54; i++) {
            if (i < 9 || i >= 45) {
                inv.setItem(i, pane);
            }
        }
        set(49, Material.BARRIER, "&c关闭", List.of(), t -> player.closeInventory());
    }

    @Override
    public Inventory getInventory() {
        return inv;
    }

    void set(int slot, ItemStack it, Consumer<ClickType> act) {
        inv.setItem(slot, it);
        if (act != null) {
            acts.put(slot, act);
        }
    }

    void set(int slot, Material m, String name, List<String> lore, Consumer<ClickType> act) {
        set(slot, item(m, name, lore), act);
    }

    void back(Runnable to) {
        set(45, Material.ARROW, "&e返回", List.of(), t -> to.run());
    }

    void open() {
        Look.auto(player, inv);
        player.openInventory(inv);
    }

    static ItemStack item(Material m, String name, List<String> lore) {
        List<Component> l = new ArrayList<>();
        lore.forEach(s -> l.add(Text.c(s)));
        return Text.icon(m, Text.c(name), l, false);
    }

    /** 还没得到的图鉴格子。 */
    static ItemStack locked(List<String> lore) {
        return Look.mark(item(Material.GRAY_DYE, "&7还没得到", lore), "锁");
    }
}
