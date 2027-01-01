package pw.mc1800.sg.jiaren;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.IntBinaryOperator;

/** 每个时段要几个假人，以及到点该上人、下人还是不动。不碰 Bukkit，方便单独模拟。 */
final class Hours {

    enum Move { JOIN, LEAVE, NONE }

    record Range(int min, int max) {
    }

    private record Slot(int from, int to, Range range) {
    }

    private final List<Slot> slots = new ArrayList<>();
    private final Range fallback;
    private final int quietFrom;
    private final int quietTo;
    private final IntBinaryOperator random;

    /** times 的键是「开始-结束」整点，值是「最少-最多」；没写到的钟点用 fallback。 */
    Hours(Map<String, String> times, String quiet, Range fallback, IntBinaryOperator random) {
        this.fallback = fallback;
        this.random = random;
        times.forEach((k, v) -> {
            int[] h = pair(k);
            int[] n = pair(v);
            if (h[0] >= h[1] || h[1] > 24 || n[0] > n[1]) {
                throw new IllegalArgumentException(k + ": " + v);
            }
            slots.add(new Slot(h[0], h[1], new Range(n[0], n[1])));
        });
        int[] q = quiet == null || quiet.isBlank() ? new int[]{0, 0} : pair(quiet);
        quietFrom = q[0];
        quietTo = q[1];
    }

    private static int[] pair(String s) {
        String[] p = s.trim().split("-");
        if (p.length != 2) {
            throw new IllegalArgumentException(s);
        }
        return new int[]{Integer.parseInt(p[0].trim()), Integer.parseInt(p[1].trim())};
    }

    Range at(int hour) {
        for (Slot s : slots) {
            if (hour >= s.from && hour < s.to) {
                return s.range;
            }
        }
        return fallback;
    }

    /** 安静时段：只下不上，人数够少后就不动。 */
    boolean quiet(int hour) {
        return hour >= quietFrom && hour < quietTo;
    }

    /** 人数不在这个时段的范围里，要尽快调整。 */
    boolean off(int hour, int online) {
        Range r = at(hour);
        return online > r.max || online < r.min && !quiet(hour);
    }

    Move next(int hour, int online, boolean canAdd) {
        Range r = at(hour);
        if (online > r.max) {
            return Move.LEAVE;
        }
        if (quiet(hour)) {
            return Move.NONE;
        }
        if (online < r.min) {
            return canAdd ? Move.JOIN : Move.NONE;
        }
        if (online < r.max && canAdd && random.applyAsInt(0, 1) == 1) {
            return Move.JOIN;
        }
        return online > 0 ? Move.LEAVE : Move.NONE;
    }
}
