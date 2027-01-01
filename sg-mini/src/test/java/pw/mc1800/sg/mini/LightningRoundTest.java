package pw.mc1800.sg.mini;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class LightningRoundTest {
    private LightningRound round() { return new LightningRound(123, 0, 30000, 2000); }

    @Test void sameSequenceAtDifferentSpeeds() {
        var a = round();
        var b = round();
        for (int i = 0; i < 25; i++) {
            int t = a.target();
            assertTrue(t >= 0 && t < 9);
            assertEquals(t, b.target());
            assertTrue(a.click(t, i * 100));
            assertTrue(b.click(t, i * 1000));
            assertNotEquals(t, a.target());
        }
        assertEquals(new LightningRound.Score(25, 25), b.score());
    }

    @Test void wrongAndTimeoutBreakCombo() {
        var r = round();
        r.click(r.target(), 300);
        r.click(r.target(), 500);
        assertFalse(r.click((r.target() + 1) % 9, 510));
        assertEquals(0, r.combo());
        r.click(r.target(), 600);
        assertFalse(r.click(r.target(), 2600));
        assertEquals(0, r.combo());
        assertEquals(new LightningRound.Score(3, 2), r.score());
    }

    @Test void noLatePoints() {
        var r = round();
        assertTrue(r.expire(29999));
        assertEquals(1, r.seconds(29999));
        assertTrue(r.finished(30000));
        assertFalse(r.click(r.target(), 30000));
        assertEquals(0, r.score().hits());
    }

    @Test void tieBreak() {
        var a = new LightningRound.Score(4, 3);
        assertTrue(a.compareTo(new LightningRound.Score(4, 2)) > 0);
        assertTrue(a.compareTo(new LightningRound.Score(5, 1)) < 0);
        assertEquals(0, a.compareTo(new LightningRound.Score(4, 3)));
    }

    @Test void lobbyClosesAtStartAndCapsAtThree() {
        var match = new LightningMatch(5000);
        assertTrue(match.join(0));
        assertTrue(match.join(1));
        assertFalse(match.join(2));
        assertFalse(match.leave());
        assertTrue(match.join(4999));
        assertFalse(match.leave());
        assertFalse(match.join(5000));
        assertFalse(match.leave());
        assertTrue(match.leave());
    }

    @Test void abandonedLobbyAndSoloCannotBeJoined() {
        var match = new LightningMatch(5000);
        assertTrue(match.leave());
        assertFalse(match.join(1000));
        assertFalse(new LightningMatch(1000).join(1000));
    }
}
