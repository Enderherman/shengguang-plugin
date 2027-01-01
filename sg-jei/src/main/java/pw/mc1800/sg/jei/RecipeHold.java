package pw.mc1800.sg.jei;

import io.netty.channel.ChannelDuplexHandler;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelPromise;
import java.util.concurrent.TimeUnit;

/**
 * 每条连接一个，只在 netty 线程里跑。JReiProxyServer 的发包顺序是：配方，然后补一个原版的「配方更新」包。
 *
 * <p>Fabric：JEI 收到「配方更新」包时才读配方。所以扣住进服的第一个，等到补的那个就丢掉第一个、放行第二个；
 * 等不到（原版客户端、没装 JEI、版本不同）就到时间照常发。
 *
 * <p>NeoForge 正好相反：客户端收到「配方更新」包会清掉刚收到的配方。所以先放行扣住的，再发配方，补的那个吞掉。
 */
final class RecipeHold extends ChannelDuplexHandler {

    /** JReiProxyServer 最晚在进服 3 秒后发配方，多等 1 秒 */
    static final long HOLD_MILLIS = 4000;

    private final Packets packets;
    private boolean joined;
    private boolean swallowNext;
    private Object held;
    private ChannelPromise heldPromise;

    RecipeHold(Packets packets) {
        this.packets = packets;
    }

    @Override
    public void write(ChannelHandlerContext ctx, Object msg, ChannelPromise promise) {
        if (packets.isRecipeUpdate(msg)) {
            if (swallowNext) {
                swallowNext = false;
                promise.trySuccess();
                return;
            }
            if (!joined) {
                joined = true;
                held = msg;
                heldPromise = promise;
                ctx.executor().schedule(() -> release(ctx, true), HOLD_MILLIS, TimeUnit.MILLISECONDS);
                return;
            }
            if (held != null) {
                // 内容是同一份（服务器当前的配方集），第一个不用再发
                heldPromise.trySuccess();
                held = null;
                heldPromise = null;
            }
        } else if (packets.isNeoForgeRecipes(msg)) {
            release(ctx, false);
            swallowNext = true;
        }
        ctx.write(msg, promise);
    }

    private void release(ChannelHandlerContext ctx, boolean flush) {
        if (held == null || ctx.isRemoved()) {
            return;
        }
        Object msg = held;
        ChannelPromise promise = heldPromise;
        held = null;
        heldPromise = null;
        ctx.write(msg, promise);
        if (flush) {
            ctx.flush();
        }
    }
}
