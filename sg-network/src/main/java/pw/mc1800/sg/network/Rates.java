package pw.mc1800.sg.network;

/** 最近六十次后端发送采样。按实际时长加权，掉刻时也能看平均吞吐。 */
final class Rates {
    private final double[] samples = new double[60];
    private final double[] durations = new double[60];
    private int next;
    private double seconds, megabits;

    void add(double rate, double elapsed) {
        seconds += elapsed - durations[next];
        megabits += rate * elapsed - samples[next] * durations[next];
        samples[next] = rate;
        durations[next] = elapsed;
        next = (next + 1) % samples.length;
    }

    double average() {
        return seconds > 0 ? Math.max(0, megabits / seconds) : 0;
    }

    double peak() {
        double peak = 0;
        for (double value : samples) peak = Math.max(peak, value);
        return peak;
    }
}
