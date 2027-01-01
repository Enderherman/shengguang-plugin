package pw.mc1800.sg.choujiang;

import org.bukkit.Color;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.Particle;
import org.bukkit.Sound;
import org.bukkit.SoundCategory;
import org.bukkit.World;
import org.bukkit.entity.ArmorStand;
import org.bukkit.entity.Display;
import org.bukkit.entity.ItemDisplay;
import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.entity.EntityDamageEvent.DamageCause;
import org.bukkit.event.entity.EntityDeathEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerTeleportEvent;
import org.bukkit.inventory.ItemStack;
import org.bukkit.util.Transformation;
import org.bukkit.util.Vector;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;

/**
 * 樱花外观（particle 写 CHERRY_LEAVES 的武器外观）的特效：拿着时花瓣绕身，挥砍一道花弧，命中绽开一朵樱花，击杀樱吹雪，闪现一路花瓣。
 * 只有画面和声音，不加伤害、不推人。花弧和大樱花的图在材质包里（sg-rpg/caizhi/yinghua.py），只给装了包的人看，没装的只看到花瓣粒子。
 */
final class Sakura implements Listener {

    private static final Particle.DustOptions PINK = new Particle.DustOptions(Color.fromRGB(0xffa9cf), 0.9f);
    private static final Particle.DustOptions WHITE = new Particle.DustOptions(Color.fromRGB(0xffe6f1), 0.7f);
    /** 每一帧一个物品，标记对应材质包里的 yh_zhan_0~5、yh_hua_0~5。 */
    private static final ItemStack[] ARC = frames("zhan"), BLOOM = frames("hua");

    /** 正在放的一张动图。every：几刻换一帧；follow：跟着谁走。 */
    private static final class Show {
        final ItemDisplay e;
        final ItemStack[] frames;
        final int every;
        final Player follow;
        int age;

        Show(ItemDisplay e, ItemStack[] frames, int every, Player follow) {
            this.e = e;
            this.frames = frames;
            this.every = every;
            this.follow = follow;
        }
    }

    /** 每人的节流：上次挥、这一阵命中放了几朵、上次击杀大花。 */
    private static final class State {
        int swing = -100, hit = -100, hits, kill = -100;
        boolean left;
    }

    private final ChoujiangPlugin plugin;
    private final List<Show> shows = new ArrayList<>();
    private final Map<UUID, State> states = new HashMap<>();
    private int now;

    Sakura(ChoujiangPlugin plugin) {
        this.plugin = plugin;
    }

    private static ItemStack[] frames(String name) {
        ItemStack[] out = new ItemStack[6];
        for (int i = 0; i < out.length; i++) {
            String mark = "sg:yh_" + name + "_" + i;
            out[i] = new ItemStack(Material.PINK_PETALS);
            out[i].editMeta(m -> {
                var c = m.getCustomModelDataComponent();
                c.setStrings(List.of(mark));
                m.setCustomModelDataComponent(c);
            });
        }
        return out;
    }

    /** 主手拿着樱花外观的武器，而且这里能放特效。 */
    private boolean holds(Player p) {
        ItemStack it = p.getInventory().getItemInMainHand();
        String id = Skins.on(it);
        if (id.isEmpty() || Looks.hidden(p)) {
            return false;
        }
        Prize z = plugin.pool().prizes().get(id);
        return z != null && z.particle() == Particle.CHERRY_LEAVES && plugin.getConfig().getBoolean("sakura.on", true)
                && !plugin.getConfig().getStringList("sakura.off-worlds").contains(p.getWorld().getName());
    }

    private State state(Player p) {
        return states.computeIfAbsent(p.getUniqueId(), k -> new State());
    }

    /** 每刻一次：换帧、收掉放完的；每 4 刻给拿着的人绕花瓣。 */
    void tick() {
        now++;
        shows.removeIf(s -> {
            s.age++;
            int f = s.age / s.every;
            if (f >= s.frames.length || !s.e.isValid() || s.follow != null && (!s.follow.isOnline() || s.follow.getWorld() != s.e.getWorld())) {
                s.e.remove();
                return true;
            }
            if (s.age % s.every == 0) {
                s.e.setItemStack(s.frames[f]);
            }
            if (s.follow != null) {
                s.e.teleport(chest(s.follow, s.e.getLocation()));
            }
            return false;
        });
        if (now % 4 == 0) {
            for (Player p : plugin.getServer().getOnlinePlayers()) {
                ItemStack it = p.getInventory().getItemInMainHand();
                Prize z = plugin.pool().prizes().get(Skins.on(it));
                if (z != null) {
                    Skins.unglow(p, it, z);
                }
                if (holds(p)) {
                    orbit(p);
                }
            }
        }
    }

    /** 两串花粉一高一低绕着人转，偶尔落一片花瓣。 */
    private void orbit(Player p) {
        Location at = p.getLocation();
        for (int i = 0; i < 2; i++) {
            double a = now * 0.13 + i * Math.PI;
            Location l = at.clone().add(Math.cos(a) * 0.85, 1 + Math.sin(now * 0.05 + i * 2) * 0.75, Math.sin(a) * 0.85);
            l.getWorld().spawnParticle(Particle.DUST, l, 1, 0.03, 0.03, 0.03, 0, i == 0 ? PINK : WHITE);
        }
        if (now % 12 == 0) {
            at.getWorld().spawnParticle(Particle.CHERRY_LEAVES, at.add(0, 1.9, 0), 1, 0.5, 0.15, 0.5, 0);
        }
    }

    /** 挥砍：一道花弧，左右轮着来。 */
    void swing(Player p) {
        State s = state(p);
        if (now - s.swing < 5 || !holds(p)) {
            return;
        }
        s.swing = now;
        s.left = !s.left;
        float tilt = (float) Math.toRadians((s.left ? 24 : 156) + ThreadLocalRandom.current().nextInt(-12, 13));
        Location at = chest(p, p.getLocation());
        at.setYaw(p.getYaw());
        at.setPitch(p.getPitch());
        show(at, ARC, 1, 4f, new Quaternionf().rotateZ(tilt).rotateX((float) Math.PI / 2), Display.Billboard.FIXED, p);
        Vector dir = p.getEyeLocation().getDirection(), side = dir.clone().crossProduct(new Vector(0, 1, 0));
        if (side.lengthSquared() < 0.01) {
            return;
        }
        side.normalize();
        World w = p.getWorld();
        for (int i = -3; i <= 3; i++) {
            double a = i * 0.36;
            Location l = at.clone().add(dir.clone().multiply(Math.cos(a) * 1.9)).add(side.clone().multiply(Math.sin(a) * 1.9));
            w.spawnParticle(Particle.DUST, l, 1, 0.08, 0.08, 0.08, 0, i % 2 == 0 ? PINK : WHITE);
            if (i % 3 == 0) {
                w.spawnParticle(Particle.CHERRY_LEAVES, l, 1, 0.15, 0.15, 0.15, 0);
            }
        }
        w.playSound(at, Sound.BLOCK_CHERRY_LEAVES_BREAK, SoundCategory.PLAYERS, 0.45f, 1.5f);
    }

    /** 花弧的圆心：眼睛往下一点。朝向沿用 look 的。 */
    private static Location chest(Player p, Location look) {
        Location l = p.getEyeLocation().subtract(0, 0.45, 0);
        l.setYaw(look.getYaw());
        l.setPitch(look.getPitch());
        return l;
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onHit(EntityDamageByEntityEvent e) {
        if (!(e.getDamager() instanceof Player p) || !(e.getEntity() instanceof LivingEntity v) || v instanceof ArmorStand
                || e.getCause() != DamageCause.ENTITY_ATTACK && e.getCause() != DamageCause.ENTITY_SWEEP_ATTACK || !holds(p)) {
            return;
        }
        State s = state(p);
        if (now - s.hit >= 5) {
            s.hit = now;
            s.hits = 0;
        }
        if (++s.hits > 3) {   // 一刀扫到一群怪，最多开三朵
            return;
        }
        Location at = v.getLocation().add(0, v.getHeight() * 0.6, 0);
        Vector to = p.getEyeLocation().toVector().subtract(at.toVector());
        if (to.lengthSquared() > 0.01) {
            at.add(to.normalize().multiply(v.getWidth() / 2 + 0.25));
        }
        bloom(at, (float) Math.clamp(v.getHeight() * 0.75, 1.1, 3.5), 2);
        at.getWorld().spawnParticle(Particle.DUST, at, 8, 0.35, 0.35, 0.35, 0, PINK);
        at.getWorld().spawnParticle(Particle.CHERRY_LEAVES, at, 4, 0.35, 0.3, 0.35, 0);
        at.getWorld().playSound(at, Sound.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.PLAYERS, 0.5f, 1.6f);
    }

    /** 击杀：脚下一朵大樱花，花瓣打着旋往上飞。半秒最多一次。 */
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onKill(EntityDeathEvent e) {
        Player p = e.getEntity().getKiller();
        if (p == null || p.getWorld() != e.getEntity().getWorld() || !holds(p)) {
            return;
        }
        State s = state(p);
        if (now - s.kill < 10) {
            return;
        }
        s.kill = now;
        Location at = e.getEntity().getLocation();
        World w = at.getWorld();
        Location floor = at.clone().add(0, 0.12, 0);
        floor.setYaw(0);
        floor.setPitch(0);
        show(floor, BLOOM, 4, 4.2f, new Quaternionf().rotateX((float) Math.PI / 2), Display.Billboard.FIXED, null);
        for (int i = 0; i < 24; i++) {
            double a = i * 0.55, r = 1.3 - i * 0.035;
            Location l = at.clone().add(Math.cos(a) * r, 0.1 + i * 0.11, Math.sin(a) * r);
            w.spawnParticle(Particle.DUST, l, 1, 0.02, 0.02, 0.02, 0, i % 3 == 0 ? WHITE : PINK);
        }
        w.spawnParticle(Particle.CHERRY_LEAVES, at.clone().add(0, 2.2, 0), 14, 0.9, 0.5, 0.9, 0);
        w.playSound(at, Sound.BLOCK_CHERRY_LEAVES_BREAK, SoundCategory.PLAYERS, 0.9f, 0.8f);
        w.playSound(at, Sound.BLOCK_AMETHYST_CLUSTER_BREAK, SoundCategory.PLAYERS, 0.6f, 1.3f);
    }

    /** 拿着樱花长枪闪现：两头各开一朵，中间一路花瓣。 */
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onBlink(PlayerTeleportEvent e) {
        Location a = e.getFrom(), b = e.getTo();
        if (e.getCause() != PlayerTeleportEvent.TeleportCause.PLUGIN || a.getWorld() != b.getWorld() || !holds(e.getPlayer())) {
            return;
        }
        double d = a.distance(b);
        if (d < 1 || d > 16) {
            return;
        }
        Vector step = b.toVector().subtract(a.toVector()).multiply(0.6 / d);
        Location l = a.clone().add(0, 1, 0);
        for (double x = 0; x < d; x += 0.6, l.add(step)) {
            l.getWorld().spawnParticle(Particle.DUST, l, 2, 0.12, 0.2, 0.12, 0, PINK);
            l.getWorld().spawnParticle(Particle.CHERRY_LEAVES, l, 1, 0.2, 0.3, 0.2, 0);
        }
        bloom(a.clone().add(0, 1, 0), 2.2f, 2);
        Location floor = b.clone().add(0, 0.12, 0);
        floor.setYaw(0);
        floor.setPitch(0);
        show(floor, BLOOM, 3, 3.2f, new Quaternionf().rotateX((float) Math.PI / 2), Display.Billboard.FIXED, null);
    }

    private void bloom(Location at, float size, int every) {
        show(at, BLOOM, every, size, new Quaternionf().rotateZ(ThreadLocalRandom.current().nextFloat() * 6), Display.Billboard.CENTER, null);
    }

    private void show(Location at, ItemStack[] frames, int every, float size, Quaternionf turn, Display.Billboard face, Player follow) {
        List<Player> see = at.getWorld().getNearbyPlayers(at, 40).stream().filter(Player::hasResourcePack).toList();
        if (see.isEmpty() || shows.size() >= 60) {
            return;
        }
        ItemDisplay e = at.getWorld().spawn(at, ItemDisplay.class, x -> {
            x.setVisibleByDefault(false);
            x.setPersistent(false);
            x.setItemStack(frames[0]);
            x.setBillboard(face);
            x.setBrightness(new Display.Brightness(15, 15));
            x.setShadowRadius(0);
            x.setTeleportDuration(1);
            x.setTransformation(new Transformation(new Vector3f(), turn, new Vector3f(size), new Quaternionf()));
        });
        if (!e.isValid()) {
            return;
        }
        see.forEach(p -> p.showEntity(plugin, e));
        shows.add(new Show(e, frames, every, follow));
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        states.remove(e.getPlayer().getUniqueId());
    }

    void clear() {
        shows.forEach(s -> s.e.remove());
        shows.clear();
    }
}
