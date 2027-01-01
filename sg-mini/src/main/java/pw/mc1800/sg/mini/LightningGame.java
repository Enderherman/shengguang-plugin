package pw.mc1800.sg.mini;

import org.bukkit.Bukkit;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.Sound;
import org.bukkit.block.Block;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.Action;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.event.player.PlayerMoveEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerTeleportEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.scheduler.BukkitTask;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.HashSet;
import java.util.Set;

/** 北街机厅，只有参赛者看到自己的亮格。无人时不留定时任务。 */
final class LightningGame implements Listener {
    private final MiniPlugin plugin;
    private final Map<UUID, Seat> seats = new HashMap<>();
    private String world;
    private int x, y, seconds, wait, interval;
    private List<Integer> centers;
    private boolean enabled;
    private LightningMatch lobby;
    private BukkitTask clock;

    private static final class Seat {
        final Player player;
        final int z;
        final LightningMatch match;
        final Set<Player> hidden = new HashSet<>();
        LightningRound round;
        int shown = -1;
        long lastSecond = -1;

        Seat(Player player, int z, LightningMatch match) {
            this.player = player;
            this.z = z;
            this.match = match;
        }
    }

    LightningGame(MiniPlugin plugin) {
        this.plugin = plugin;
        load();
    }

    void load() {
        var cfg = plugin.getConfig();
        enabled = cfg.getBoolean("lightning.enabled", false);
        world = cfg.getString("lightning.world", "zhucheng");
        x = cfg.getInt("lightning.wall-x", -16);
        y = cfg.getInt("lightning.bottom-y", 65);
        centers = cfg.getIntegerList("lightning.centers-z");
        seconds = Math.clamp(cfg.getInt("lightning.seconds", 30), 5, 180);
        wait = Math.clamp(cfg.getInt("lightning.invite-seconds", 5), 1, 30);
        interval = Math.clamp(cfg.getInt("lightning.target-ms", 2000), 300, 10000);
        if (enabled && (centers.isEmpty() || centers.size() > 3 ||
                centers.stream().anyMatch(a -> centers.stream().filter(b -> Math.abs(a - b) < 3).count() > 1))) {
            enabled = false;
            plugin.getLogger().warning("闪电九宫格需要一到三面不重叠的灯墙，已关闭");
        }
    }

    boolean active(Player p) { return seats.containsKey(p.getUniqueId()); }
    private static long now() { return System.nanoTime() / 1_000_000; }

    private boolean inside(Location loc, int z) {
        return loc.getWorld().getName().equals(world) && loc.getBlockY() >= y && loc.getBlockY() <= y + 1
                && loc.getBlockX() > x && loc.getBlockX() <= x + 3 && Math.abs(loc.getBlockZ() - z) <= 1;
    }

    @EventHandler(priority = EventPriority.HIGH)
    public void interact(PlayerInteractEvent event) {
        Block b = event.getClickedBlock();
        if (!enabled || b == null || event.getAction() != Action.RIGHT_CLICK_BLOCK ||
                b.getX() != x || b.getY() < y || b.getY() > y + 2 ||
                !b.getWorld().getName().equals(world) || b.getType() != Material.BLUE_CONCRETE) return;
        for (int z : centers) {
            if (Math.abs(z - b.getZ()) > 1) continue;
            event.setCancelled(true);
            if (event.getHand() != EquipmentSlot.HAND) return;
            Player p = event.getPlayer();
            if (!inside(p.getLocation(), z)) {
                p.sendActionBar(Text.c("&e请站到这面灯墙前的地毯上"));
                return;
            }
            Seat seat = seats.get(p.getUniqueId());
            long time = now();
            if (seat == null) {
                join(p, z, time);
            } else if (seat.z == z && seat.round != null && !seat.round.finished(time)) {
                int cell = (b.getY() - y) * 3 + b.getZ() - z + 1;
                boolean hit = seat.round.click(cell, time);
                p.playSound(p.getLocation(), hit ? Sound.BLOCK_NOTE_BLOCK_PLING : Sound.BLOCK_NOTE_BLOCK_BASS,
                        0.6f, hit ? 1.7f : 0.7f);
                seat.lastSecond = -1;
                // 客户端右键预测会还原方块，等服务端确认点击后再补亮格。
                plugin.getServer().getScheduler().runTask(plugin, () -> {
                    if (seats.get(p.getUniqueId()) == seat) display(seat, now(), true);
                });
            }
            return;
        }
    }

    private void join(Player p, int z, long time) {
        if (seats.values().stream().anyMatch(s -> s.z == z)) {
            p.sendActionBar(Text.c("&c这台有人玩，请换一台"));
            return;
        }
        for (int i = 0; i < 9; i++) {
            if (p.getWorld().getBlockAt(x, y + i / 3, z + i % 3 - 1).getType() != Material.BLUE_CONCRETE) {
                p.sendMessage(Text.c("&c灯墙不完整，请换一台"));
                return;
            }
        }
        if (lobby != null && !lobby.join(time)) lobby = null;
        if (lobby == null && p.isSneaking()) {
            lobby = new LightningMatch(time + wait * 1000L);
            for (Player other : p.getWorld().getPlayers()) {
                if (!active(other) && other.getLocation().distanceSquared(p.getLocation()) <= 100)
                    other.sendMessage(Text.c("&d闪电九宫格 &f" + p.getName() + " 邀请你，" + wait + " 秒内右键空闲灯墙加入"));
            }
        }
        LightningMatch match = lobby != null ? lobby : new LightningMatch(time);
        Seat seat = new Seat(p, z, match);
        seats.put(p.getUniqueId(), seat);
        p.sendMessage(Text.c("&d闪电九宫格 &f主手右键亮格得 1 分，点错或超时断连击。"
                + seconds + " 秒内比分，同分比最长连击。离开本机退出，不限次数。"));
        if (clock == null) clock = Bukkit.getScheduler().runTaskTimer(plugin, this::tick, 1, 4);
    }

    private void tick() {
        long time = now();
        for (Seat seat : new ArrayList<>(seats.values())) {
            // 只对参赛者隐藏挡住本机的旁观者，旁观者仍能自由进出和观战。
            for (Player other : seat.player.getWorld().getPlayers()) {
                if (other != seat.player && inside(other.getLocation(), seat.z) && seat.hidden.add(other))
                    seat.player.hidePlayer(plugin, other);
            }
            seat.hidden.removeIf(other -> {
                if (other.isOnline() && inside(other.getLocation(), seat.z)) return false;
                seat.player.showPlayer(plugin, other);
                return true;
            });
            if (!inside(seat.player.getLocation(), seat.z)) {
                leave(seat.player);
            } else if (time < seat.match.start) {
                seat.player.sendActionBar(Text.c("&e等待同伴 · " + ((seat.match.start - time + 999) / 1000) + " 秒"));
            } else {
                if (seat.round == null)
                    seat.round = new LightningRound(seat.match.seed, seat.match.start, seconds * 1000L, interval);
                if (!seat.round.finished(time)) display(seat, time, false);
            }
        }
        for (Seat s : new ArrayList<>(seats.values())) {
            if (active(s.player) && s.round != null && s.round.finished(time)) finish(s.match);
        }
    }

    private void light(Seat s, int cell, boolean on) {
        if (cell < 0 || !s.player.getWorld().getName().equals(world)) return;
        Block b = s.player.getWorld().getBlockAt(x, y + cell / 3, s.z + cell % 3 - 1);
        s.player.sendBlockChange(b.getLocation(), on ? Material.OCHRE_FROGLIGHT.createBlockData() : b.getBlockData());
    }

    private void display(Seat s, long time, boolean force) {
        LightningRound round = s.round;
        round.expire(time);
        if (s.shown != round.target() || force) {
            light(s, s.shown, false);
            s.shown = round.target();
            light(s, s.shown, true);
            if (!force) s.player.playSound(s.player.getLocation(), Sound.BLOCK_NOTE_BLOCK_CHIME, 0.5f, 1.2f);
        }
        if (s.lastSecond != round.seconds(time) || force) {
            s.lastSecond = round.seconds(time);
            s.player.sendActionBar(Text.c("&e" + s.lastSecond + " 秒 &f· &b" + round.score().hits()
                    + " 分 &f· &d" + round.combo() + " 连击"));
        }
    }

    private void finish(LightningMatch match) {
        var players = seats.values().stream().filter(s -> s.match == match)
                .sorted((a, b) -> b.round.score().compareTo(a.round.score())).toList();
        StringBuilder results = new StringBuilder("&5━━━━ &d闪电九宫格 &5━━━━");
        for (Seat s : players) {
            boolean winner = players.size() > 1 && s.round.score().equals(players.getFirst().round.score());
            results.append(winner ? "\n&e★ " : "\n&f").append(s.player.getName()).append("  ").append(s.round.score().display());
        }
        for (Seat s : players) {
            Player p = s.player;
            release(s);
            p.sendMessage(Text.c(results + "\n&a右键再来一局，蹲下右键邀请附近玩家"));
            plugin.store().lightning(p.getUniqueId(), p.getName(), s.round.score()).whenComplete((message, error) -> {
                if (error != null) plugin.database().logError("保存闪电九宫格成绩", error);
                if (plugin.isEnabled()) Bukkit.getScheduler().runTask(plugin, () -> {
                    if (p.isOnline()) p.sendMessage(Text.c(error == null ? message : "&c成绩读写失败，请联系服主"));
                });
            });
        }
    }

    private void release(Seat s) {
        light(s, s.shown, false);
        seats.remove(s.player.getUniqueId());
        for (Player other : s.hidden) s.player.showPlayer(plugin, other);
        if (s.match.leave() && lobby == s.match) lobby = null;
        if (seats.isEmpty() && clock != null) {
            clock.cancel();
            clock = null;
        }
    }

    private void leave(Player p) {
        Seat s = seats.get(p.getUniqueId());
        if (s == null) return;
        release(s);
        p.sendActionBar(Text.c("&e已退出闪电九宫格，本局不计分"));
    }

    @EventHandler(ignoreCancelled = true, priority = EventPriority.MONITOR)
    public void move(PlayerMoveEvent event) {
        Seat s = seats.get(event.getPlayer().getUniqueId());
        if (s != null && !inside(event.getTo(), s.z)) leave(s.player);
    }

    @EventHandler(ignoreCancelled = true, priority = EventPriority.MONITOR)
    public void teleport(PlayerTeleportEvent event) { leave(event.getPlayer()); }

    @EventHandler
    public void quit(PlayerQuitEvent event) { leave(event.getPlayer()); }

    void stop() {
        for (Seat s : new ArrayList<>(seats.values())) leave(s.player);
    }
}
