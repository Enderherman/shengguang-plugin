package pw.mc1800.sg.mini;

import java.util.Random;

/** 每名玩家独立推进，同场同种子。用单调时钟，迟到的点击不能补分。 */
final class LightningRound {
    record Score(int hits, int best) implements Comparable<Score> {
        public int compareTo(Score other) {
            int cmp = Integer.compare(hits, other.hits);
            return cmp != 0 ? cmp : Integer.compare(best, other.best);
        }
        String display() { return hits + " 分 · 最长 " + best + " 连击"; }
    }

    private final Random random;
    private final long interval, end;
    private long deadline;
    private int target, hits, combo, best;

    LightningRound(long seed, long now, long duration, long interval) {
        random = new Random(seed);
        this.interval = interval;
        end = now + duration;
        deadline = now + interval;
        target = random.nextInt(9);
    }

    private void next() {
        target = (target + 1 + random.nextInt(8)) % 9;
    }

    boolean expire(long now) {
        if (now < deadline || finished(now)) return false;
        combo = 0;
        do {
            next();
            deadline += interval;
        } while (now >= deadline);
        return true;
    }

    boolean click(int cell, long now) {
        if (finished(now) || expire(now)) return false;
        if (cell != target) {
            combo = 0;
            return false;
        }
        hits++;
        best = Math.max(best, ++combo);
        next();
        deadline = now + interval;
        return true;
    }

    boolean finished(long now) { return now >= end; }
    long seconds(long now) { return Math.max(0, end - now + 999) / 1000; }
    int target() { return target; }
    int combo() { return combo; }
    Score score() { return new Score(hits, best); }
}
