package pw.mc1800.sg.network;

import io.netty.buffer.Unpooled;
import io.netty.channel.ChannelDuplexHandler;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.concurrent.atomic.AtomicIntegerArray;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** 用内存管道检查原样透传、分类启停和连接清理，无需启动 Bukkit。 */
class TrafficTest {
    @Test void passThroughAndDetach() {
        var c = new EmbeddedChannel();
        c.pipeline().addLast("packet_handler", new ChannelDuplexHandler());
        var t = new Traffic(c);
        var counts = new AtomicIntegerArray(Traffic.LABELS.length);
        t.start();
        t.classify(counts);
        c.runPendingTasks();
        assertTrue(t.attached);
        assertFalse(t.failed);
        var buf = Unpooled.buffer().writeInt(123).skipBytes(1);
        try {
            c.writeOutbound(buf);
            assertSame(buf, c.readOutbound());
            assertEquals(3, t.sent);
            assertEquals(1, counts.get(8));
            assertEquals(1, buf.readerIndex());
            c.writeInbound(buf);
            assertSame(buf, c.readInbound());
            assertEquals(3, t.received);
            t.classify(null);
            c.runPendingTasks();
            assertNull(c.pipeline().get(Traffic.TYPES));
            c.writeOutbound(buf);
            assertSame(buf, c.readOutbound());
            assertEquals(6, t.sent);
            assertEquals(1, counts.get(8));
            t.close();
            c.runPendingTasks();
            assertNull(c.pipeline().get(Traffic.BYTES));
            assertFalse(t.attached);
            assertEquals(1, buf.refCnt());
        } finally {
            buf.release();
            c.finishAndReleaseAll();
        }
    }

    @Test void missingPacketHandlerKeepsByteMeter() {
        var c = new EmbeddedChannel();
        var t = new Traffic(c);
        t.start();
        t.classify(new AtomicIntegerArray(Traffic.LABELS.length));
        c.runPendingTasks();
        assertTrue(t.failed);
        assertTrue(t.attached);
        t.close();
        c.runPendingTasks();
        c.finishAndReleaseAll();
    }
}
