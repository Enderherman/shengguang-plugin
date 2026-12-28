package pw.mc1800.sg.surv;

import org.bukkit.damage.DamageSource;
import org.bukkit.damage.DamageType;
import org.bukkit.entity.AreaEffectCloud;
import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.entity.AreaEffectCloudApplyEvent;
import org.bukkit.event.entity.PotionSplashEvent;
import org.bukkit.potion.PotionEffect;
import org.bukkit.potion.PotionEffectType;

import java.util.ArrayList;
import java.util.List;

/**
 * 关了 PVP 的世界里，服务端把「自己扔的伤害药水伤到自己」也当成 PVP 拦掉（中毒、虚弱等持续效果不受影响）。
 * 这里只给扔药水的人自己补上这份伤害，数值照原版；对别的玩家仍然无效，PVP 开关不动。
 */
final class SelfPotion implements Listener {

    /** 滞留药水云里瞬间效果只算一半，照原版。 */
    private static final double CLOUD_SCALE = 0.5;

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onSplash(PotionSplashEvent e) {
        if (!(e.getPotion().getShooter() instanceof Player p) || !e.getAffectedEntities().contains(p)) return;
        hurt(p, e.getPotion().getEffects(), e.getIntensity(p));
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onCloud(AreaEffectCloudApplyEvent e) {
        AreaEffectCloud cloud = e.getEntity();
        if (!(cloud.getSource() instanceof Player p)) return;
        for (LivingEntity le : e.getAffectedEntities()) {
            if (!le.equals(p)) continue;
            List<PotionEffect> effects = new ArrayList<>(cloud.getCustomEffects());
            if (cloud.getBasePotionType() != null) effects.addAll(cloud.getBasePotionType().getPotionEffects());
            hurt(p, effects, CLOUD_SCALE);
            return;
        }
    }

    private static void hurt(Player p, Iterable<PotionEffect> effects, double scale) {
        if (p.getWorld().getPVP()) return; // 开着 PVP 时服务端自己会算，别扣两次
        for (PotionEffect ef : effects) {
            if (!ef.getType().equals(PotionEffectType.INSTANT_DAMAGE)) continue;
            int damage = damage(ef.getAmplifier(), scale);
            // 不写伤害来源是谁，否则又会被当成 PVP 拦掉
            if (damage > 0) p.damage(damage, DamageSource.builder(DamageType.MAGIC).build());
        }
    }

    /** 原版瞬间伤害：6 × 2^等级 × 强度，四舍五入。 */
    static int damage(int amplifier, double scale) {
        return (int) (scale * (6 << amplifier) + 0.5);
    }
}
