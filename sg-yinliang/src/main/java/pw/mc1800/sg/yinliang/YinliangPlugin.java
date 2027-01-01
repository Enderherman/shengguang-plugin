package pw.mc1800.sg.yinliang;

import io.netty.channel.Channel;
import io.netty.channel.ChannelHandler;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelOutboundHandlerAdapter;
import io.netty.channel.ChannelPromise;
import org.bukkit.command.Command;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.plugin.java.JavaPlugin;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.logging.Level;

public final class YinliangPlugin extends JavaPlugin implements Listener {

    private static final String NAME = "sg_yinliang";

    private record Rule(String sound, String category, float times) {
    }

    private volatile List<Rule> rules = List.of();
    private SoundPacket packet;
    private volatile boolean warned;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        try {
            packet = new SoundPacket();
        } catch (ReflectiveOperationException | LinkageError e) {
            getLogger().log(Level.SEVERE, "这个服务端版本的声音包变了，音量不调", e);
            return;
        }
        read();
        getServer().getPluginManager().registerEvents(this, this);
        getServer().getOnlinePlayers().forEach(this::hook);
    }

    @Override
    public void onDisable() {
        for (Player p : getServer().getOnlinePlayers()) {
            try {
                Channel c = channel(p);
                c.eventLoop().execute(() -> {
                    if (c.pipeline().get(NAME) != null) {
                        c.pipeline().remove(NAME);
                    }
                });
            } catch (ReflectiveOperationException e) {
                getLogger().log(Level.WARNING, "没摘干净 " + p.getName(), e);
            }
        }
    }

    private void read() {
        reloadConfig();
        List<Rule> l = new ArrayList<>();
        for (Map<?, ?> m : getConfig().getMapList("rules")) {
            if (m.get("sound") instanceof String s && m.get("times") instanceof Number n) {
                l.add(new Rule(s, m.get("category") instanceof String c ? c : "", Math.max(0f, n.floatValue())));
            }
        }
        rules = List.copyOf(l);
        getLogger().info("调小的声音 " + l.size() + " 条：" + l);
    }

    @Override
    public boolean onCommand(CommandSender s, Command c, String label, String[] args) {
        if (packet != null && args.length == 1 && args[0].equals("reload")) {
            read();
            s.sendMessage("已重读，" + rules.size() + " 条");
            return true;
        }
        return false;
    }

    @EventHandler(priority = EventPriority.LOWEST)
    public void onJoin(PlayerJoinEvent e) {
        hook(e.getPlayer());
    }

    private void hook(Player p) {
        try {
            Channel c = channel(p);
            c.eventLoop().execute(() -> {
                if (c.pipeline().get("packet_handler") != null && c.pipeline().get(NAME) == null) {
                    c.pipeline().addBefore("packet_handler", NAME, new Quiet());
                }
            });
        } catch (ReflectiveOperationException e) {
            warn(e);
        }
    }

    private static Channel channel(Player p) throws ReflectiveOperationException {
        Object handle = p.getClass().getMethod("getHandle").invoke(p);
        Object listener = handle.getClass().getField("connection").get(handle);
        Object connection = listener.getClass().getField("connection").get(listener);
        return (Channel) connection.getClass().getField("channel").get(connection);
    }

    private void warn(Throwable e) {
        if (!warned) {
            warned = true;
            getLogger().log(Level.WARNING, "调音量出错，声音照原样发（之后同样的错不再提示）", e);
        }
    }

    @ChannelHandler.Sharable
    private final class Quiet extends ChannelOutboundHandlerAdapter {

        @Override
        public void write(ChannelHandlerContext ctx, Object msg, ChannelPromise promise) throws Exception {
            Object out = msg;
            if (packet.is(msg)) {
                try {
                    String name = packet.name(msg);
                    for (Rule r : rules) {
                        if (name.startsWith(r.sound) && (r.category.isEmpty() || r.category.equalsIgnoreCase(packet.category(msg)))) {
                            out = packet.quieter(msg, r.times);
                            break;
                        }
                    }
                } catch (Throwable e) {
                    warn(e);
                    out = msg;
                }
            }
            super.write(ctx, out, promise);
        }
    }
}
