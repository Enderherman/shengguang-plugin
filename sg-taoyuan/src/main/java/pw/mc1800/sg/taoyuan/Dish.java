package pw.mc1800.sg.taoyuan;

import org.bukkit.Material;

import java.util.List;
import java.util.Map;

/** 一道菜。cost 的写法和收集包一样，优质作物写 good:WHEAT。scroll 是要先学会的食谱（MythicMobs 物品名），没有就是人人会做。with 是第二种效果，有它的就是珍馐。 */
record Dish(String id, String name, Material look, Buffs.Kind kind, Buffs.Kind with, int seconds, Map<String, Integer> cost, long value, String scroll, List<String> story) implements Meal {

    boolean fine() {
        return with != null;
    }
}
