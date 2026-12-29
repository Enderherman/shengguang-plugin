package pw.mc1800.sg.taoyuan;

import org.junit.jupiter.api.Test;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

class OrdersTest {

    private static final List<String> RARE = List.of("dish:d0", "dish:d1", "dish:d2", "dish:d3");

    private static List<Dish> menu() {
        List<Dish> l = new ArrayList<>();
        for (int i = 0; i < 16; i++) {
            l.add(new Dish("d" + i, "菜" + i, null, Buffs.Kind.FARM, null, 3600, Map.of(), 10, i < 4 ? "SG_ShiPu" : null, List.of()));
        }
        return l;
    }

    @Test
    void sameDaySameOrdersAndAtMostOneNeedsAScroll() {
        LocalDate start = LocalDate.of(2026, 12, 25);
        for (int i = 0; i < 60; i++) {
            List<Orders.Order> o = Orders.of(start.plusDays(i), menu(), List.of(), 5);
            assertEquals(o, Orders.of(start.plusDays(i), menu(), List.of(), 5));
            assertEquals(5, o.size());
            assertEquals(5, o.stream().map(x -> x.need().keySet()).distinct().count());
            assertTrue(o.stream().filter(x -> x.need().keySet().stream().anyMatch(k -> RARE.contains(k))).count() <= 1);
        }
        assertTrue(!Orders.of(start, menu(), List.of(), 5).equals(Orders.of(start.plusDays(1), menu(), List.of(), 5)));
    }

    @Test
    void drinksOnlyEveryOtherDayAndFeastPairsADrink() {
        List<Drink> drinks = List.of(new Drink("mijiu", "米酒", null, Buffs.Kind.FARM, 1800, 20, List.of()));
        LocalDate day = LocalDate.of(2027, 2, 1);
        long withDrink = java.util.stream.IntStream.range(0, 10)
                .filter(i -> Orders.of(day.plusDays(i), menu(), drinks, 5).stream().anyMatch(o -> o.need().containsKey("brew:mijiu"))).count();
        assertEquals(5, withDrink);
        assertEquals(2, Orders.theme(day, menu(), drinks, true).need().size());
        assertEquals(1, Orders.theme(day, menu(), List.of(), true).need().size());
        assertTrue(Orders.theme(day, menu(), drinks, false).theme());
    }

    @Test
    void weekStartsOnMonday() {
        assertEquals("2026-12-21", Orders.week(LocalDate.of(2026, 12, 27)));
        assertEquals("2026-12-28", Orders.week(LocalDate.of(2026, 12, 28)));
    }

    @Test
    void fineDishesOnlyShowUpInWeeklyOrders() {
        List<Dish> l = menu();
        for (int i = 0; i < 4; i++) {
            l.add(new Dish("fine" + i, "珍馐" + i, null, Buffs.Kind.FARM, Buffs.Kind.ROAD, 7200, Map.of(), 200, null, List.of()));
        }
        LocalDate monday = LocalDate.of(2026, 12, 28);
        for (int i = 0; i < 60; i++) {
            assertTrue(Orders.of(monday.plusDays(i), l, List.of(), 5).stream().noneMatch(o -> o.need().toString().contains("fine")));
        }
        List<Orders.Order> week = Orders.fine(monday, l, 2);
        assertEquals(2, week.stream().map(Orders.Order::need).distinct().count());
        assertEquals(week, Orders.fine(monday.plusDays(6), l, 2));
        assertTrue(java.util.stream.IntStream.range(1, 6).anyMatch(i -> !week.equals(Orders.fine(monday.plusWeeks(i), l, 2))));
    }

    @Test
    void cropFindsFollowTimeAndWeather() {
        var r = new java.util.Random(1);
        Crops.Crop c = new Crops.Crop("c", "c", null, null, List.of(new Crops.Find("a", "a", false, "day", 0, 0),
                new Crops.Find("b", "b", false, "night", 0, 0), new Crops.Find("k", "k", true, "", 3, 12)));
        int rare = 0;
        int king = 0;
        for (int i = 0; i < 1_000_000; i++) {
            Crops.Find f = c.pick(true, false, 0.01, 0.0005, r);
            if (f != null) {
                assertTrue(!f.id().equals("a"));
                rare += f.king() ? 0 : 1;
                king += f.king() ? 1 : 0;
            }
        }
        assertEquals(10_000, rare, 500);
        assertEquals(500, king, 100);
        for (int i = 0; i < 1000; i++) {
            double w = c.finds().get(2).roll(r);
            assertTrue(w >= 3 && w <= 12);
        }
    }
}
