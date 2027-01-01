package pw.mc1800.sg.network;

import io.netty.buffer.ByteBuf;
import io.netty.channel.*;
import java.util.concurrent.atomic.AtomicIntegerArray;

/** 在连接首端只读字节长度。分类独立挂在编码前，两个处理器都原样透传。 */
final class Traffic extends ChannelDuplexHandler {
    static final String BYTES = "sg_network_bytes", TYPES = "sg_network_types";
    static final String[] LABELS = {"区块", "粒子", "实体移动", "实体属性", "首领栏", "容器", "计分板", "声音", "其他"};
    // 单连接只有事件循环写，主线程只读累计值。
    volatile long sent, received;
    volatile boolean attached, failed;
    private final Channel channel;
    private final ChannelOutboundHandlerAdapter classifier = new ChannelOutboundHandlerAdapter() {
        @Override
        public void write(ChannelHandlerContext ctx, Object msg, ChannelPromise promise) {
            var current = counts;
            if (current != null) current.incrementAndGet(category(msg.getClass().getSimpleName()));
            ctx.write(msg, promise);
        }
    };
    private volatile AtomicIntegerArray counts;

    Traffic(Channel channel) {
        this.channel = channel;
    }

    void start() {
        submit(() -> {
            channel.pipeline().addFirst(BYTES, this);
            attached = true;
        });
    }

    void classify(AtomicIntegerArray totals) {
        counts = totals;
        submit(() -> {
            ChannelPipeline p = channel.pipeline();
            if (totals == null) {
                if (p.context(classifier) != null) p.remove(classifier);
            } else if (p.context(classifier) == null) {
                p.addBefore("packet_handler", TYPES, classifier);
            }
        });
    }

    void close() {
        counts = null;
        submit(() -> {
            ChannelPipeline p = channel.pipeline();
            if (p.context(this) != null) p.remove(this);
            if (p.context(classifier) != null) p.remove(classifier);
            attached = false;
        });
    }

    private void submit(Runnable change) {
        try {
            channel.eventLoop().execute(() -> {
                if (!channel.isOpen()) return;
                try {
                    change.run();
                } catch (RuntimeException | LinkageError ex) {
                    failed = true;
                }
            });
        } catch (RuntimeException ex) {
            failed = true;
        }
    }

    @Override
    public void write(ChannelHandlerContext ctx, Object msg, ChannelPromise promise) {
        if (msg instanceof ByteBuf buf) sent += buf.readableBytes();
        ctx.write(msg, promise);
    }

    @Override
    public void channelRead(ChannelHandlerContext ctx, Object msg) {
        if (msg instanceof ByteBuf buf) received += buf.readableBytes();
        ctx.fireChannelRead(msg);
    }

    static int category(String name) {
        return switch (name) {
            case "ClientboundLevelChunkWithLightPacket" -> 0;
            case "ClientboundLevelParticlesPacket" -> 1;
            case "Pos", "PosRot", "Rot", "ClientboundTeleportEntityPacket", "ClientboundEntityPositionSyncPacket" -> 2;
            case "ClientboundSetEntityDataPacket", "ClientboundUpdateAttributesPacket" -> 3;
            case "ClientboundBossEventPacket" -> 4;
            case "ClientboundContainerSetContentPacket", "ClientboundContainerSetSlotPacket" -> 5;
            case "ClientboundSetScorePacket", "ClientboundSetObjectivePacket", "ClientboundSetPlayerTeamPacket" -> 6;
            case "ClientboundSoundPacket", "ClientboundSoundEntityPacket" -> 7;
            default -> 8;
        };
    }
}
