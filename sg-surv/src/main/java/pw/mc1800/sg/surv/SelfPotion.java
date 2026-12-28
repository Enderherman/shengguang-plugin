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
import org.bukkit.potion.PotionEffectTypeCategory;

import java.util.ArrayList;
import java.util.List;

/**
 * 自己扔的负面药水照原版对自己生效，对别的玩家仍然无效，PVP 开关不动。原来有两处会挡：
 * 1. AuraSkills 防御能力 No Debuff 按概率（防御 100 级时必定）把负面喷溅药水的强度清零，不管是谁扔的。
 *    这里把自己扔的恢复回来；女巫和别人扔的照样挡。
 * 2. 关了 PVP 的世界里，服务端把「自己扔的伤害药水伤到自己」也当成 PVP 拦掉，这里照原版数值补上。
 */
final class SelfPotion implements Listener {

    /** 滞留药水云里瞬间效果只算一半，照原版。 */
    private static final double CLOUD_SCALE = 0.5;

    /** 技能插件改动之前，这瓶药水对扔的人自己的强度。同一个事件里先记后用。 */
    private PotionSplashEvent current;
    private double original;

    @EventHandler(priority = EventPriority.LOW, ignoreCancelled = true)
    public void onSplashStart(PotionSplashEvent e) {
        current = null;
        if (!(e.getPotion().getShooter() instanceof Player p) || !harmful(e.getPotion().getEffects())) return;
        current = e;
        original = e.getIntensity(p);
    }

    // 要等所有技能都改完才知道有没有被清零，所以放在最后
    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onSplash(PotionSplashEvent e) {
        if (current != e || !(e.getPotion().getShooter() instanceof Player p)) return;
        current = null;
        if (e.getIntensity(p) <= 0) {
            if (original <= 0) return; // 本来就没溅到自己
            e.setIntensity(p, original);
        }
        hurt(p, e.getPotion().getEffects(), e.getIntensity(p));
    }

    @EventHandler(priority = EventPriority.MONITOR, ignoreCancelled = true)
    public void onCloud(AreaEffectCloudApplyEvent e) {
        AreaEffectCloud cloud = e.getEntity();
        if (!(cloud.getSource() instanceof Player p)) return;
        for (LivingEntity le : e.getAffectedEntities()) {
            if (!le.equals(p)) continue;
            hurt(p, effects(cloud), CLOUD_SCALE);
            return;
        }
    }

    static List<PotionEffect> effects(AreaEffectCloud cloud) {
        List<PotionEffect> effects = new ArrayList<>(cloud.getCustomEffects());
        if (cloud.getBasePotionType() != null) effects.addAll(cloud.getBasePotionType().getPotionEffects());
        return effects;
    }

    static boolean harmful(Iterable<PotionEffect> effects) {
        for (PotionEffect ef : effects) {
            if (ef.getType().getCategory() == PotionEffectTypeCategory.HARMFUL) return true;
        }
        return false;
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
