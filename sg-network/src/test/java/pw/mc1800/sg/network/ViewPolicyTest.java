package pw.mc1800.sg.network;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;

/** 模拟按秒采样，验证视距上限、保护期和降级恢复边界。 */
class ViewPolicyTest {
    private final ViewPolicy.Rules r = new ViewPolicy.Rules(4, 2, 15, 10, 30, 60, 12, 20, 80, 45);
    private final ViewPolicy policy = new ViewPolicy(0);

    private int sample(int sec, int ping, double speed, double chunks, double mspt) {
        return policy.target(r, sec, 10, 6, true, speed, chunks, ping, mspt, false, 600);
    }

    @Test void worldCapNeverRaisesDistance() {
        assertEquals(10, sample(14, 40, 0, 0, 20));
        assertEquals(6, sample(15, 40, 0, 0, 20));
        assertEquals(3, policy.target(r, 16, 3, 6, false, 0, 0, 40, 20, false, 600));
        assertEquals(10, policy.target(r, 17, 10, 0, true, 0, 0, 40, 20, false, 600));
    }

    @Test void stableHighPingAndServerLagDoNotTrigger() {
        for (int t = 15; t < 100; t++) assertEquals(6, sample(t, 220, 35, 60, 20));
        for (int t = 100; t < 150; t++) assertEquals(6, sample(t, 400, 35, 60, 55));
        for (int t = 150; t < 200; t++) assertEquals(6, sample(t, 400, 0, 60, 20));
        for (int t = 200; t < 250; t++) assertEquals(6, sample(t, 400, 35, 0, 20));
    }

    @Test void sustainedPressureCooldownAndSlowRecovery() {
        sample(1, 40, 0, 0, 20);
        for (int t = 15; t < 25; t++) assertEquals(6, sample(t, 180, 30, 50, 20));
        for (int t = 25; t < 55; t++) assertEquals(5, sample(t, 180, 30, 50, 20));
        for (int t = 55; t < 120; t++) assertEquals(4, sample(t, 180, 30, 50, 20));
        for (int t = 120; t < 180; t++) assertEquals(4, sample(t, 45, 0, 0, 20));
        for (int t = 180; t < 240; t++) assertEquals(5, sample(t, 45, 0, 0, 20));
        assertEquals(6, sample(240, 45, 0, 0, 20));
    }

    @Test void interruptedPressureAndNewWorldRestartTimers() {
        sample(1, 40, 0, 0, 20);
        sample(15, 200, 30, 50, 20);
        sample(24, 40, 0, 0, 20);
        assertEquals(6, sample(25, 200, 30, 50, 20));
        assertEquals(10, new ViewPolicy(25).target(r, 26, 10, 5, true, 30, 50, 200, 20, false, 600));
    }

    @Test void sharedBudgetTargetsOnlyHeavyRunners() {
        assertEquals(false, ViewPolicy.overShare(0, 20, 4, 9));
        assertEquals(false, ViewPolicy.overShare(10, 9, 4, 8));
        assertEquals(false, ViewPolicy.overShare(10, 14, 4, 2));
        assertEquals(true, ViewPolicy.overShare(10, 14, 4, 9));
        for (int t = 15; t <= 25; t++) {
            int target = policy.target(r, t, 10, 6, true, 22, 40, 30, 20, true, 600);
            assertEquals(t == 25 ? 5 : 6, target);
        }
    }

    @Test void fastFlightProtectsHorizonAndTeleportClearsHistory() {
        for (int t = 15; t <= 50; t++)
            assertEquals(6, policy.target(r, t, 10, 6, true, 90, 70, 300, 20, true, 600));
        policy.resetMotion();
        assertEquals(2, policy.forecast(16, 80, 600));
        assertEquals(0, policy.forecast(90, 300, 0));
    }
}
