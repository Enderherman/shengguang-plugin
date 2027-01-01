package pw.mc1800.sg.network;

/** 每位玩家独有的视距建议。保护期采集延迟基线，拥堵与恢复都要求连续采样。 */
final class ViewPolicy {
    record Rules(int minimum, int maxDrop, int grace, int pressure, int cooldown, int recovery,
                 int speed, int chunks, int extraPing, int maxMspt) {}

    private double baseline;
    private double motion;
    private int drop;
    private long busySince = -1, calmSince = -1, lastChange = -1;
    private final long joined;
    private String reason = "等待采样";

    String reason() {
        return reason;
    }

    static boolean overShare(double budget, double total, int online, double sent) {
        return budget > 0 && online > 1 && total > budget && sent > budget / online;
    }

    void resetMotion() {
        motion = 0;
        busySince = calmSince = -1;
    }

    // 只给动态降级设下限，不强制加载前方的地形。
    int forecast(double speed, int ping, int horizon) {
        motion = motion == 0 ? speed : 0.6 * motion + 0.4 * speed;
        if (horizon == 0 || speed == 0) return 0;
        double seconds = (horizon + Math.clamp(ping, 0, 400)) / 1000.0;
        return 1 + (int) Math.ceil(motion * seconds / 16);
    }

    ViewPolicy(long now) {
        joined = now;
    }

    int target(Rules r, long now, int normal, int cap, boolean adaptive, double speed,
               double chunks, int ping, double mspt, boolean shared, int horizon) {
        int reserve = forecast(speed, ping, horizon);
        reason = cap <= 0 ? "未管理" : "保护期";
        if (ping > 0 && (baseline == 0 || ping < baseline)) baseline = ping;
        if (now - joined < r.grace || cap <= 0) return normal;
        int limit = Math.min(normal, cap);
        int max = Math.min(r.maxDrop, Math.max(0, limit - r.minimum));
        drop = Math.min(drop, max);
        reason = limit < normal ? "世界上限" : "保留原视距";
        if (!adaptive) return limit;
        boolean pressure = speed >= r.speed && chunks >= r.chunks && mspt < r.maxMspt
                && (shared || (baseline > 0 && ping >= baseline + r.extraPing));
        if (pressure) {
            reason = shared ? "超出后端份额" : "跑图时延迟升高";
            if (limit - drop - 1 < reserve) reason = "高速移动，保留可见半径";
            if (busySince < 0) busySince = now;
            calmSince = -1;
        } else {
            busySince = -1;
            if (drop > 0) reason = "等待逐级恢复";
            if (calmSince < 0) calmSince = now;
            if (ping > 0 && ping < baseline + r.extraPing) baseline += (ping - baseline) * 0.05;
        }
        if (lastChange < 0 || now - lastChange >= r.cooldown) {
            if (busySince >= 0 && now - busySince >= r.pressure && drop < max && limit - drop - 1 >= reserve) {
                drop++;
                busySince = lastChange = now;
            } else if (calmSince >= 0 && now - calmSince >= r.recovery && drop > 0) {
                drop--;
                calmSince = lastChange = now;
            }
        }
        return limit - drop;
    }
}
