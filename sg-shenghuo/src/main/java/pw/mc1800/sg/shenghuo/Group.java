package pw.mc1800.sg.shenghuo;

import org.bukkit.Material;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** 一类东西，同类的都收。 */
record Group(String id, String name, Material icon, Set<String> items, List<String> text) {

    boolean has(ItemStack it) {
        String id = Prices.id(it);
        return id != null && (items.contains(id) || id.startsWith("dish:") && items.contains("dish:*"));
    }

    int count(Player p) {
        int n = 0;
        for (ItemStack it : p.getInventory().getStorageContents()) {
            n += has(it) ? it.getAmount() : 0;
        }
        return n;
    }

    /** 从背包里拿，最多 max 个；返回每种各拿了几个。 */
    Map<String, Integer> take(Player p, int max) {
        Map<String, Integer> got = new LinkedHashMap<>();
        ItemStack[] all = p.getInventory().getStorageContents();
        int left = max;
        for (int i = 0; i < all.length && left > 0; i++) {
            if (!has(all[i])) {
                continue;
            }
            int n = Math.min(left, all[i].getAmount());
            left -= n;
            got.merge(Prices.id(all[i]), n, Integer::sum);
            all[i].setAmount(all[i].getAmount() - n);
            if (all[i].getAmount() <= 0) {
                all[i] = null;
            }
        }
        p.getInventory().setStorageContents(all);
        return got;
    }
}
