package pw.mc1800.sg.network;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;

/** 覆盖不等长采样和旧峰值过期。 */
class RatesTest {
    @Test void durationWeightedRing() {
        Rates rates = new Rates();
        assertEquals(0, rates.average());
        rates.add(10, 1);
        rates.add(2, 3);
        assertEquals(4, rates.average());
        assertEquals(10, rates.peak());
        for (int i = 0; i < 59; i++) rates.add(2, 1);
        assertEquals(2, rates.peak());
        assertEquals(2, rates.average());
    }
}
