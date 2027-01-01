package pw.mc1800.sg.jei;

import io.netty.channel.Channel;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.logging.Level;
import net.kyori.adventure.key.Key;
import org.bukkit.plugin.Plugin;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.plugin.messaging.Messenger;

/**
 * JEI 一收到原版的「配方更新」包就开始建列表，这个包在进服最早的时候就发了，插件补发的配方总是晚一步，
 * 所以 JEI 必定先弹一次红字。这里把进服的第一个「配方更新」包扣住，等 JReiProxyServer 发完配方再放行。
 */
public final class JeiPlugin extends JavaPlugin {

    private static final Key KEY = Key.key("sgjei", "hold_recipes");
    private static final String PKG = "io.papermc.paper.network.";

    @Override
    public void onEnable() {
        closeClientChannels();
        try {
            Packets packets = new Packets();
            // 这两个类在 Paper 服务端里，不在 paper-api 里，只能反射
            Class<?> listenerType = Class.forName(PKG + "ChannelInitializeListener");
            Class<?> holder = Class.forName(PKG + "ChannelInitializeListenerHolder");
            Object listener = Proxy.newProxyInstance(listenerType.getClassLoader(), new Class<?>[] {listenerType},
                    (proxy, method, args) -> switch (method.getName()) {
                        case "afterInitChannel" -> {
                            attach((Channel) args[0], packets);
                            yield null;
                        }
                        case "equals" -> proxy == args[0];
                        case "hashCode" -> System.identityHashCode(proxy);
                        default -> "SG-Jei listener";
                    });
            Method add = holder.getMethod("addListener", Key.class, listenerType);
            add.invoke(null, KEY, listener);
            getLogger().info("已启用：进服时等服务器配方先到，再让 JEI 建列表。");
        } catch (ReflectiveOperationException | LinkageError e) {
            // 只影响那句红字，配方照样由 JReiProxyServer 补发
            getLogger().log(Level.WARNING, "这个 Paper 版本接不上，JEI 进服时仍会先提示一次红字，其它不受影响。", e);
        }
    }

    @Override
    public void onDisable() {
        try {
            Class.forName(PKG + "ChannelInitializeListenerHolder").getMethod("removeListener", Key.class).invoke(null, KEY);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // 没接上过，不用管
        }
    }

    /**
     * 不再接收 JEI / REI 发来的「拿物品」「一键摆配方」请求，客户端就不会以为服务器支持。
     * 一键摆配方由客户端指定从哪些格子拿东西，不看开着的是不是工作台，能把菜单里的展示物品拿走，不能开。
     * JReiProxyServer 的配置里也关了，这里是让按钮跟以前一样，不会点了没反应。
     */
    private void closeClientChannels() {
        Plugin proxy = getServer().getPluginManager().getPlugin("JReiProxyServer");
        Messenger messenger = getServer().getMessenger();
        for (String channel : messenger.getIncomingChannels(proxy)) {
            if (channel.startsWith("jei:") || channel.startsWith("roughlyenoughitems:")) {
                messenger.unregisterIncomingPluginChannel(proxy, channel);
            }
        }
    }

    private static void attach(Channel channel, Packets packets) {
        RecipeHold hold = new RecipeHold(packets);
        // packet_handler 是最后一个处理器，发包从它往前走，放在它前面才能看到还没编码的包
        if (channel.pipeline().get("packet_handler") != null) {
            channel.pipeline().addBefore("packet_handler", "sg_jei_hold", hold);
        } else {
            channel.pipeline().addLast("sg_jei_hold", hold);
        }
    }
}
