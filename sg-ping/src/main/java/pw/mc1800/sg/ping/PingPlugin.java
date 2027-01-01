package pw.mc1800.sg.ping;

import com.google.inject.Inject;
import com.velocitypowered.api.event.PostOrder;
import com.velocitypowered.api.event.Subscribe;
import com.velocitypowered.api.event.proxy.ProxyInitializeEvent;
import com.velocitypowered.api.event.proxy.ProxyPingEvent;
import com.velocitypowered.api.proxy.ProxyServer;
import com.velocitypowered.api.proxy.server.RegisteredServer;
import com.velocitypowered.api.proxy.server.ServerPing;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;

/**
 * 每 10 秒 ping 一次各区。区服自己报的人数（含 FakePresence）减去代理连到该区的真人，就是该区的假人数。
 * 区服关着或没回应时，该区按 0 算。只改服务器列表的人数，不碰代理的真实在线数。
 */
public final class PingPlugin {
    private final ProxyServer proxy;
    private final Logger log;
    private final Map<String, Integer> extra = new ConcurrentHashMap<>();

    @Inject
    public PingPlugin(ProxyServer proxy, Logger log) {
        this.proxy = proxy;
        this.log = log;
    }

    @Subscribe
    public void onInit(ProxyInitializeEvent e) {
        proxy.getScheduler().buildTask(this, this::poll).repeat(Duration.ofSeconds(10)).schedule();
        log.info("服务器列表人数会算上各区的假人");
    }

    private void poll() {
        for (RegisteredServer s : proxy.getAllServers()) {
            String name = s.getServerInfo().getName();
            s.ping().orTimeout(5, TimeUnit.SECONDS).whenComplete((p, err) -> {
                int online = err != null || p == null ? 0 : p.getPlayers().map(ServerPing.Players::getOnline).orElse(0);
                int n = Math.max(0, online - s.getPlayersConnected().size());
                Integer old = extra.put(name, n);
                if (old == null ? n > 0 : old != n) {
                    log.info("{} 假人 {}", name, n);
                }
            });
        }
    }

    @Subscribe(order = PostOrder.LATE)
    public void onPing(ProxyPingEvent e) {
        ServerPing p = e.getPing();
        if (p.getPlayers().isEmpty()) {
            return;
        }
        int sum = extra.values().stream().mapToInt(Integer::intValue).sum();
        if (sum > 0) {
            e.setPing(p.asBuilder().onlinePlayers(p.getPlayers().get().getOnline() + sum).build());
        }
    }
}
