package pw.mc1800.sg.quest;

import net.kyori.adventure.bossbar.BossBar;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.event.HoverEvent;
import org.bukkit.Bukkit;
import org.bukkit.Material;
import org.bukkit.Sound;
import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.entity.Player;
import org.bukkit.event.inventory.InventoryType;
import org.bukkit.inventory.Inventory;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * 新人引导（config.yml 的 guide）。跟着一个章节（guide.chapter）走：
 * 第一次进服弹出「新手上路」页，屏幕上方常驻一条「现在做什么」，做到了自动发奖并说下一步。
 * 只自动管注册没几天的人；/xinshou 谁都能打开，/xinshou on|off 自己开关整个引导：关了就没有上方那一条，也不在聊天框说下一步，奖励照发。
 */
final class Guide {

    private static final int SIZE = 45;
    private static final int STEP = 13;

    private final QuestPlugin pl;
    /** 提醒过「做到了，去领奖」的任务，不重复提醒 */
    private final Map<UUID, String> told = new HashMap<>();
    private final Map<UUID, BossBar> bars = new HashMap<>();

    Guide(QuestPlugin pl) {
        this.pl = pl;
    }

    private ConfigurationSection cfg() {
        return pl.getConfig().getConfigurationSection("guide");
    }

    /** 本区开了引导、章节也在：返回章节，否则 null。 */
    private Chapter configured() {
        ConfigurationSection c = cfg();
        return c == null || !c.getBoolean("enabled", false) ? null : pl.chapters.get(c.getString("chapter", ""));
    }

    boolean enabled() {
        return configured() != null;
    }

    /** 这个人现在归引导管：返回章节，不归就是 null。自己开过的老玩家也算。 */
    private Chapter chapter(Player p) {
        Chapter ch = configured();
        if (ch == null || pl.chapterDone(ch, pl.data(p))) {
            return null;
        }
        long age = System.currentTimeMillis() - p.getFirstPlayed();
        boolean fresh = p.getFirstPlayed() <= 0 || age <= cfg().getLong("new-days", 7) * 86_400_000L;
        return fresh || pl.data(p).guideBar > 0 ? ch : null;
    }

    /** 做到了会自动发奖的任务，进服时不用再提醒去领。 */
    boolean manages(Player p, Quest q) {
        return barOn(p) && chapter(p) == q.chapter && cfg().getBoolean("auto-claim", true) && q.conds.stream().noneMatch(c -> c.take);
    }

    private boolean barOn(Player p) {
        return chapter(p) != null && pl.data(p).guideBar >= 0;
    }

    private Quest current(Chapter ch, PData d) {
        for (Quest q : ch.quests) {
            if (pl.status(q, d) == QuestPlugin.St.OPEN) {
                return q;
            }
        }
        return null;
    }

    private boolean met(Player p, Quest q, PData d) {
        return q.conds.stream().allMatch(c -> c.met(pl, p, d));
    }

    private ConfigurationSection step(Quest q) {
        return cfg().getConfigurationSection("steps." + q.id.substring(q.chapter.id.length() + 1));
    }

    /** 一句话说这一步怎么做：steps.<任务>.bar，没写就用任务说明第一句。 */
    private String how(Quest q) {
        ConfigurationSection s = step(q);
        String t = s == null ? "" : s.getString("bar", "");
        return !t.isEmpty() ? t : QuestPlugin.strip(q.desc.stream().filter(x -> !x.startsWith("&7")).findFirst().orElse(q.name));
    }

    private static int done(Chapter ch, PData d) {
        return (int) ch.quests.stream().filter(q -> d.done.containsKey(q.id)).count();
    }

    // ------------------------------------------------------------------ 进服、下一步

    void join(Player p) {
        told.remove(p.getUniqueId());
        if (chapter(p) == null) {
            return;
        }
        Bukkit.getScheduler().runTaskLater(pl, () -> {
            Chapter ch = p.isOnline() ? chapter(p) : null;
            if (ch == null) {
                return;
            }
            PData d = pl.data(p);
            boolean first = !d.seen && d.done.isEmpty();
            d.seen = true;
            d.dirty = true;
            if (!first) {
                next(p, ch);
                return;
            }
            for (String l : cfg().getStringList("welcome")) {
                p.sendMessage(Text.c(l.replace("{player}", p.getName())));
            }
            Component row = Component.empty();
            for (Map<?, ?> b : cfg().getMapList("buttons")) {
                row = row.append(button(String.valueOf(b.get("text")), String.valueOf(b.get("command")), String.valueOf(b.get("hover"))))
                        .append(Component.text("  "));
            }
            p.sendMessage(row);
            p.playSound(p.getLocation(), Sound.BLOCK_NOTE_BLOCK_CHIME, 1f, 1.2f);
            // 他自己已经开着别的界面就不抢
            if (cfg().getBoolean("open-on-first-join", true) && !p.isDead()
                    && p.getOpenInventory().getTopInventory().getType() == InventoryType.CRAFTING) {
                open(p);
            }
        }, cfg().getLong("delay-ticks", 100));
    }

    /** 领完一个任务：说下一步做什么；整章做完就告诉他接下来去哪。 */
    void claimed(Player p, Quest q) {
        if (q.chapter != configured()) {
            return;
        }
        Chapter ch = chapter(p);
        if (ch != null) {
            next(p, ch);
        } else if (pl.chapterDone(q.chapter, pl.data(p))) {
            for (String l : cfg().getStringList("finish")) {
                p.sendMessage(Text.c(l.replace("{player}", p.getName()))
                        .clickEvent(ClickEvent.runCommand("/renwu")));
            }
        }
    }

    private void next(Player p, Chapter ch) {
        PData d = pl.data(p);
        Quest q = current(ch, d);
        if (q == null || d.guideBar < 0 || met(p, q, d)) {
            return;   // 已经做到的由 tick 发奖或提醒
        }
        Component line = Text.c("&a[新手引导] &f下一步：" + q.name + " &7" + how(q) + " ");
        ConfigurationSection s = step(q);
        String cmd = s == null ? "" : s.getString("command", "");
        line = line.append(cmd.isEmpty() ? button("&b&l[看新手页]", "/xinshou", "&f看这一步怎么做")
                : button(s.getString("text", "&b&l[点我]"), cmd, s.getString("hover", "")));
        p.sendMessage(line);
    }

    /** 每 2 秒：做到了就发奖（或提醒去领），刷新上方那一条。 */
    void tick(Player p) {
        Chapter ch = chapter(p);
        PData d = pl.data(p);
        if (ch == null || !d.seen) {
            hide(p);
            return;
        }
        Quest q = current(ch, d);
        if (q != null && met(p, q, d)) {
            boolean auto = cfg().getBoolean("auto-claim", true) && q.conds.stream().noneMatch(c -> c.take);
            if (auto && !QuestPlugin.bagFull(p)) {
                pl.claim(p, q);
                if (p.getOpenInventory().getTopInventory().getHolder() instanceof QuestPlugin.Holder h && h.kind.equals("guide")) {
                    open(p);
                }
                ch = chapter(p);
                q = ch == null ? null : current(ch, d);
            } else if (d.guideBar >= 0 && !q.id.equals(told.put(p.getUniqueId(), q.id))) {
                p.sendMessage(Text.c("&a[新手引导] &f「" + QuestPlugin.strip(q.name) + "」做到了！ "
                                + (auto ? "&e背包空出 3 格就自动发奖 " : ""))
                        .append(button("&6&l[点我领奖]", "/xinshou", "&f打开新手页领奖")));
                p.playSound(p.getLocation(), Sound.ENTITY_PLAYER_LEVELUP, 1f, 1.4f);
            }
        }
        if (ch == null || q == null || d.guideBar < 0) {
            hide(p);
        } else {
            show(p, ch, q, d);
        }
    }

    // ------------------------------------------------------------------ 屏幕上方那一条

    private void show(Player p, Chapter ch, Quest q, PData d) {
        int n = ch.quests.size();
        int fin = done(ch, d);
        double part = 0;
        String count = "";
        for (Cond c : q.conds) {
            long need = Math.max(1, c.need());
            long cur = Math.min(need, c.current(pl, p, d));
            part += (double) cur / need / q.conds.size();
            if (need > 1 && cur < need && count.isEmpty()) {
                count = " &a" + Text.num(cur / c.scale) + "&7/" + Text.num(need / c.scale);
            }
        }
        Component title = Text.c("&a新手引导 &e" + (fin + 1) + "&7/" + n + " &f" + how(q) + count);
        float prog = (float) Math.max(0, Math.min(1, (fin + part) / n));
        BossBar b = bars.get(p.getUniqueId());
        if (b == null) {
            b = BossBar.bossBar(title, prog, BossBar.Color.GREEN, BossBar.Overlay.PROGRESS);
            bars.put(p.getUniqueId(), b);
            p.showBossBar(b);
        } else {
            b.name(title);
            b.progress(prog);
        }
    }

    private void hide(Player p) {
        BossBar b = bars.remove(p.getUniqueId());
        if (b != null) {
            p.hideBossBar(b);
        }
    }

    /** /xinshou on|off 和新手页里的开关。 */
    void toggle(Player p, boolean on) {
        PData d = pl.data(p);
        d.guideBar = on ? 1 : -1;
        d.dirty = true;
        if (on) {
            d.seen = true;
        }
        tick(p);
        p.sendMessage(Text.c(!on ? "&a[新手引导] &f引导已关，奖励照样自动发。想再打开输入 &e/xinshou on"
                : enabled() && pl.chapterDone(configured(), d) ? "&a[新手引导] &f第一章你已经做完了，不用再跟引导" : "&a[新手引导] &f引导已开"));
    }

    // ------------------------------------------------------------------ 新手页

    void open(Player p) {
        Chapter ch = configured();
        if (ch == null) {
            return;
        }
        PData d = pl.data(p);
        QuestPlugin.Holder h = new QuestPlugin.Holder("guide", ch.id);
        Inventory inv = Bukkit.createInventory(h, SIZE, Text.c(cfg().getString("title", "&8新手上路")));
        h.inv = inv;
        for (int i = 0; i < SIZE; i++) {
            if (i < 9 || i >= SIZE - 9) {
                inv.setItem(i, Text.icon(pl.filler(), "&r", List.of(), false));
            }
        }
        inv.setItem(4, Text.icon(Material.KNOWLEDGE_BOOK, cfg().getString("header-name", "&a&l新手上路"), cfg().getStringList("header-lore"), false));

        Quest q = current(ch, d);
        int fin = done(ch, d);
        int n = ch.quests.size();
        List<Component> lore = new ArrayList<>();
        if (q == null) {
            lore.add(Text.c("&a第一章已经做完了"));
            lore.add(Text.c("&f后面的主线、支线都在生存任务里"));
            lore.add(Text.c(""));
            lore.add(Text.c("&e点击打开生存任务"));
            inv.setItem(STEP, Text.iconC(Material.WRITABLE_BOOK, "&6&l接着做生存任务", lore, true));
            h.slots.put(STEP, "main");
        } else {
            boolean ok = met(p, q, d);
            ConfigurationSection s = step(q);
            String cmd = s == null ? "" : s.getString("command", "");
            q.desc.forEach(x -> lore.add(Text.c(x)));
            lore.add(Text.c(""));
            q.conds.forEach(c -> lore.add(Text.c(" " + c.line(pl, p, d))));
            lore.add(Text.c("&f奖励："));
            lore.addAll(q.reward.lines);
            lore.add(Text.c(""));
            lore.add(Text.c(ok ? "&a&l做到了，点击领奖" : cmd.isEmpty() ? "&e做到了会自动发奖" : "&e&l▶ 点击：" + s.getString("go", "带我去")));
            inv.setItem(STEP, Text.iconC(q.icon, "&6&l现在做这个：" + q.name, lore, true));
            h.slots.put(STEP, "guide:step");
        }
        inv.setItem(STEP - 2, Text.icon(ch.icon, ch.name, List.of("&f一共 " + n + " 步，每一步都有奖励", "",
                "&f进度：&e" + fin + "&7/" + n + " " + QuestPlugin.bar(fin, n), "", "&e点击看全部步骤"), false));
        h.slots.put(STEP - 2, "ch:" + ch.id);
        inv.setItem(STEP + 2, Text.icon(Material.COMPASS, cfg().getString("tips-name", "&b&l常用操作"), cfg().getStringList("tips"), false));

        ConfigurationSection cs = cfg().getConfigurationSection("cards");
        if (cs != null) {
            for (String k : cs.getKeys(false)) {
                int slot = cs.getInt(k + ".slot", -1);
                if (slot < 9 || slot >= SIZE - 9 || h.slots.containsKey(slot) || slot == STEP + 2) {
                    pl.getLogger().warning("guide.cards." + k + " 的格子 " + slot + " 不能用");
                    continue;
                }
                inv.setItem(slot, Text.icon(Text.mat(cs.getString(k + ".icon"), Material.PAPER), cs.getString(k + ".name", k),
                        cs.getStringList(k + ".lore"), false));
                h.slots.put(slot, "guide:card:" + k);
            }
        }

        inv.setItem(SIZE - 9, Text.icon(Material.ARROW, "&f&l打开主菜单", List.of(), false));
        h.slots.put(SIZE - 9, "menu");
        if (q != null) {
            boolean on = barOn(p);
            inv.setItem(SIZE - 5, Text.icon(on ? Material.LIME_DYE : Material.GRAY_DYE, on ? "&a新手引导：开" : "&7新手引导：关",
                    List.of("&f开着时，屏幕上方和聊天框会告诉你下一步做什么", "&f关掉就都不显示，做到了奖励照样自动发", "&f也可以输入 &e/xinshou on &f或 &e/xinshou off", "", on ? "&e点击关掉" : "&e点击打开"), false));
            h.slots.put(SIZE - 5, "guide:bar");
        }
        inv.setItem(SIZE - 1, Text.icon(Material.BARRIER, "&c&l关闭", List.of("&7随时输入 /xinshou 再打开"), false));
        h.slots.put(SIZE - 1, "close");
        if (Look.on()) {
            Look.mark(inv.getItem(STEP - 2), "ch_" + ch.id, "", false);
        }
        p.openInventory(Look.dress(p, h, inv, cfg().getString("title", "&8新手上路"), "rz_xinshou", q == null ? Map.of() : Map.of(STEP, met(p, q, d) ? 'l' : 'z')));
    }

    void click(Player p, String act) {
        Chapter ch = configured();
        if (ch == null) {
            p.closeInventory();
            return;
        }
        PData d = pl.data(p);
        if (act.equals("bar")) {
            toggle(p, !barOn(p));
            open(p);
        } else if (act.equals("step")) {
            Quest q = current(ch, d);
            if (q == null) {
                open(p);
                return;
            }
            if (met(p, q, d)) {
                pl.claim(p, q);
                open(p);
                return;
            }
            ConfigurationSection s = step(q);
            String cmd = s == null ? "" : s.getString("command", "");
            if (cmd.isEmpty()) {
                p.closeInventory();
                p.sendMessage(Text.c("&a[新手引导] &f" + how(q) + "，做到了会自动发奖"));
            } else {
                run(p, cmd);
            }
        } else if (act.startsWith("card:")) {
            String cmd = cfg().getString("cards." + act.substring(5) + ".command", "");
            if (!cmd.isBlank()) {
                run(p, cmd);
            }
        }
    }

    /** 替玩家执行指令；performCommand 不触发指令事件，这里补记「用过这个指令」。 */
    private void run(Player p, String cmd) {
        String c = cmd.startsWith("/") ? cmd.substring(1) : cmd;
        p.closeInventory();
        pl.recordCommand(p, c);
        p.performCommand(c);
    }

    void quit(Player p) {
        told.remove(p.getUniqueId());
        bars.remove(p.getUniqueId());
    }

    private static Component button(String text, String command, String hover) {
        Component c = Text.c(text).clickEvent(ClickEvent.runCommand(command));
        return hover.isEmpty() || hover.equals("null") ? c : c.hoverEvent(HoverEvent.showText(Text.c(hover)));
    }
}
