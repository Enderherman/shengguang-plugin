package pw.mc1800.sg.mini;

import java.util.concurrent.ThreadLocalRandom;

/** 邀请窗口在开始时关闭，独立开局的玩家不影响其他人的时钟。 */
final class LightningMatch {
    final long seed = ThreadLocalRandom.current().nextLong();
    final long start;
    private int count = 1;

    LightningMatch(long start) { this.start = start; }

    boolean join(long now) {
        if (now >= start || count == 0 || count >= 3) return false;
        count++;
        return true;
    }

    boolean leave() { return --count == 0; }
}
