package pw.mc1800.sg.rpg;

import io.papermc.paper.datacomponent.DataComponentTypes;
import io.papermc.paper.datacomponent.item.Tool;
import io.papermc.paper.registry.RegistryAccess;
import io.papermc.paper.registry.RegistryKey;
import io.papermc.paper.registry.keys.tags.BlockTypeTagKeys;
import net.kyori.adventure.util.TriState;
import org.bukkit.Location;
import org.bukkit.Material;
import org.bukkit.NamespacedKey;
import org.bukkit.block.Block;
import org.bukkit.entity.Player;
import org.bukkit.event.Event;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.block.Action;
import org.bukkit.event.player.PlayerInteractEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.inventory.EquipmentSlot;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.ItemMeta;

import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.logging.Level;

/**
 * 神器「鹤嘴锄」：斧、铲、锄三合一（照匠魂的 Mattock）。
 * 挖掘靠物品自带的 tool 组件，客户端和服务端算的一样；物品本身是下界合金锄，锄地走原版。
 * 铲土径、剥树皮、刮铜锈直接借原版铲子和斧子的右键逻辑，铜箱子、铜门这些才不会丢东西或只变一半。
 */
final class Mattock implements Listener {

    private final RpgPlugin plugin;
    private final Map<UUID, Integer> usedTick = new HashMap<>();
    private VanillaUse vanilla;

    Mattock(RpgPlugin plugin) {
        this.plugin = plugin;
        try {
            vanilla = new VanillaUse();
        } catch (ReflectiveOperationException | RuntimeException e) {
            plugin.getLogger().log(Level.WARNING, "鹤嘴锄的铲土径、剥树皮用不了（服务端内部名字变了），锄地和挖掘不受影响", e);
        }
    }

    static boolean is(GearCatalog.Piece piece) {
        return "MATTOCK".equalsIgnoreCase(piece.ability());
    }

    static void applyTool(ItemStack it, GearCatalog.Piece piece) {
        float speed = (float) piece.num("mining-speed", 9.9);
        var blocks = RegistryAccess.registryAccess().getRegistry(RegistryKey.BLOCK);
        Tool.Builder tool = Tool.tool().defaultMiningSpeed(1f).damagePerBlock(1);
        for (var tag : List.of(BlockTypeTagKeys.MINEABLE_AXE, BlockTypeTagKeys.MINEABLE_SHOVEL, BlockTypeTagKeys.MINEABLE_HOE)) {
            tool.addRule(Tool.rule(blocks.getTag(tag), speed, TriState.TRUE));
        }
        it.setData(DataComponentTypes.TOOL, tool.build());
    }

    /** 没有材质包的人看到 look 这个原版物品；有材质包的按 look-data 换成专门画的。 */
    static void applyLook(ItemMeta meta, GearCatalog.Piece piece) {
        List<String> look = piece.list("look");
        meta.setItemModel(look.isEmpty() ? null : NamespacedKey.minecraft(look.getFirst()));
        var data = meta.getCustomModelDataComponent();
        data.setStrings(piece.list("look-data"));
        meta.setCustomModelDataComponent(data);
    }

    @EventHandler(priority = EventPriority.HIGHEST)
    public void onUse(PlayerInteractEvent e) {
        Block b = e.getClickedBlock();
        if (e.getAction() != Action.RIGHT_CLICK_BLOCK || b == null || vanilla == null) {
            return;
        }
        Player p = e.getPlayer();
        if (e.getHand() == EquipmentSlot.OFF_HAND) {
            // 客户端以为锄头对原木没用，会接着用副手；刚剥完皮就别再把副手的火把放上去
            Integer t = usedTick.get(p.getUniqueId());
            if (t != null && plugin.getServer().getCurrentTick() - t <= 1) {
                e.setCancelled(true);
            }
            return;
        }
        ItemStack it = e.getItem();
        if (!GearItems.isGear(it) || e.useItemInHand() == Event.Result.DENY || e.useInteractedBlock() == Event.Result.DENY) {
            return;
        }
        GearCatalog.Piece piece = plugin.gear().pieces().get(GearItems.pieceId(it));
        if (piece == null || !is(piece)) {
            return;
        }
        Material type = b.getType();
        Material tool;
        if (tillable(type)) {
            if (!p.isSneaking()) {
                return;   // 原版锄地
            }
            tool = Material.NETHERITE_SHOVEL;
        } else {
            if (type.isInteractable() && !p.isSneaking()) {
                return;   // 开铜门、开铜箱子
            }
            tool = Material.NETHERITE_AXE;
        }
        if (!GearItems.ownedBy(it, p.getUniqueId())
                || plugin.shenqiStore() != null && plugin.shenqiStore().isVoid(it)
                || plugin.gear().shenqiDisabledWorlds().contains(b.getWorld().getName())
                || !allowed(p, piece, b.getLocation())) {
            if (tool == Material.NETHERITE_SHOVEL) {
                e.setUseItemInHand(Event.Result.DENY);
            }
            return;
        }
        try {
            if (vanilla.use(tool, p, e)) {
                e.setUseItemInHand(Event.Result.DENY);
                e.setUseInteractedBlock(Event.Result.DENY);
                usedTick.put(p.getUniqueId(), plugin.getServer().getCurrentTick());
                p.swingMainHand();
            }
        } catch (ReflectiveOperationException ex) {
            plugin.getLogger().log(Level.WARNING, "鹤嘴锄右键出错", ex);
        }
    }

    @EventHandler
    public void onQuit(PlayerQuitEvent e) {
        usedTick.remove(e.getPlayer().getUniqueId());
    }

    private static boolean tillable(Material m) {
        return switch (m) {
            case GRASS_BLOCK, DIRT, COARSE_DIRT, ROOTED_DIRT, PODZOL, MYCELIUM -> true;
            default -> false;
        };
    }

    /** 保护插件按手里的物品判断，认不出锄头能剥皮，所以别人的领地、地皮在这里挡。 */
    private static boolean allowed(Player p, GearCatalog.Piece piece, Location loc) {
        String w = loc.getWorld().getName();
        if (piece.list("own-plot-worlds").contains(w)) {
            return PlotHook.isMember(p, loc);
        }
        if (piece.list("own-island-worlds").contains(w)) {
            return IslandHook.isMember(p, loc);
        }
        return !piece.list("own-res-worlds").contains(w) || ResidenceHook.isOpen(p, loc);
    }

    /** 调原版物品的右键（net.minecraft 的 Item.useOn）。Paper 没有对应的接口，只能反射。 */
    private static final class VanillaUse {
        private final Constructor<?> context;
        private final Constructor<?> hit;
        private final Constructor<?> vec;
        private final Constructor<?> pos;
        private final Class<?> direction;
        private final Object mainHand;
        private final Method useOn;
        private final Method consumes;
        private final Method nmsCopy;
        private final Method getItem;

        @SuppressWarnings({"unchecked", "rawtypes"})
        VanillaUse() throws ReflectiveOperationException {
            Class<?> player = Class.forName("net.minecraft.world.entity.player.Player");
            Class<?> hand = Class.forName("net.minecraft.world.InteractionHand");
            Class<?> hitClass = Class.forName("net.minecraft.world.phys.BlockHitResult");
            Class<?> vecClass = Class.forName("net.minecraft.world.phys.Vec3");
            Class<?> posClass = Class.forName("net.minecraft.core.BlockPos");
            Class<?> ctx = Class.forName("net.minecraft.world.item.context.UseOnContext");
            direction = Class.forName("net.minecraft.core.Direction");
            Class<?> stack = Class.forName("net.minecraft.world.item.ItemStack");
            context = ctx.getConstructor(Class.forName("net.minecraft.world.level.Level"), player, hand, stack, hitClass);
            nmsCopy = Class.forName("org.bukkit.craftbukkit.inventory.CraftItemStack").getMethod("asNMSCopy", ItemStack.class);
            useOn = stack.getMethod("getItem").getReturnType().getMethod("useOn", ctx);
            hit = hitClass.getConstructor(vecClass, direction, posClass, boolean.class);
            vec = vecClass.getConstructor(double.class, double.class, double.class);
            pos = posClass.getConstructor(int.class, int.class, int.class);
            mainHand = Enum.valueOf((Class) hand, "MAIN_HAND");
            consumes = Class.forName("net.minecraft.world.InteractionResult").getMethod("consumesAction");
            getItem = stack.getMethod("getItem");
        }

        @SuppressWarnings({"unchecked", "rawtypes"})
        boolean use(Material tool, Player p, PlayerInteractEvent e) throws ReflectiveOperationException {
            Block b = e.getClickedBlock();
            Location at = e.getInteractionPoint() == null ? b.getLocation().add(0.5, 0.5, 0.5) : e.getInteractionPoint();
            Object handle = p.getClass().getMethod("getHandle").invoke(p);
            Object h = hit.newInstance(vec.newInstance(at.getX(), at.getY(), at.getZ()),
                    Enum.valueOf((Class) direction, e.getBlockFace().name()),
                    pos.newInstance(b.getX(), b.getY(), b.getZ()), false);
            // 26.3 起能剥皮、铲路写在物品自己的组件里，所以要给一把真的斧子或铲子
            Object stack = nmsCopy.invoke(null, new ItemStack(tool));
            Object level = b.getWorld().getClass().getMethod("getHandle").invoke(b.getWorld());
            Object result = useOn.invoke(getItem.invoke(stack), context.newInstance(level, handle, mainHand, stack, h));
            return (boolean) consumes.invoke(result);
        }
    }
}
