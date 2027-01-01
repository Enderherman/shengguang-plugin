package pw.mc1800.sg.shenghuo;

import dev.aurelium.auraskills.api.event.skill.XpGainEvent;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;

/** 单独一个类：没装 AuraSkills 时不会加载它。 */
final class AuraHook implements Listener {

    private final ShenghuoPlugin plugin;

    AuraHook(ShenghuoPlugin plugin) {
        this.plugin = plugin;
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onXp(XpGainEvent e) {
        if (plugin.on("pets")) {
            plugin.pets().gain(e.getPlayer(), e.getSkill().getId().getKey(), e.getAmount());
        }
    }
}
