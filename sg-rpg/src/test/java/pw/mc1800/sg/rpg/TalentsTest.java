package pw.mc1800.sg.rpg;

import org.junit.jupiter.api.Test;
import pw.mc1800.sg.rpg.Talents.Branch;
import pw.mc1800.sg.rpg.Talents.Node;

import java.util.Arrays;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class TalentsTest {

    @Test
    void onePointPerFiveLevelsUpToTwenty() {
        assertEquals(0, Talents.points(4, 5, 20));
        assertEquals(1, Talents.points(5, 5, 20));
        assertEquals(20, Talents.points(100, 5, 20));
        assertEquals(20, Talents.points(140, 5, 20));
    }

    @Test
    void everyBranchCostsTenAndSavesRoundTrip() {
        for (Branch b : Branch.values()) {
            assertEquals(10, Arrays.stream(Node.values()).filter(n -> n.branch == b).mapToInt(n -> n.max).sum());
        }
        Map<Node, Integer> m = Talents.parse("blade:4,combo:9,nope:3,far:x");
        assertEquals(Map.of(Node.BLADE, 4, Node.COMBO, 3), m);
        assertEquals(m, Talents.parse(Talents.write(m)));
        assertTrue(Talents.parse(null).isEmpty());
    }

    private static double full(Node n) {
        return n.max * n.per / 100;
    }

    @Test
    void noBranchAddsMoreThanAQuarterDamage() {
        assertTrue((1 + full(Node.BLADE)) * (1 + 5 * full(Node.COMBO)) <= 1.25);
        assertTrue((1 + full(Node.CRUSH)) * (1 + full(Node.SUNDER)) <= 1.25);
        assertTrue(1 + full(Node.COUNTER) <= 1.25);
        assertTrue((1 + full(Node.STRING)) * (1 + full(Node.FAR)) <= 1.25);
    }
}
