package pw.mc1800.sg.taoyuan;

/** 吃的或喝的，能在身上留一段加成。 */
interface Meal {

    String id();

    String name();

    Buffs.Kind kind();

    /** 珍馐才有的第二种效果，没有是 null。 */
    default Buffs.Kind with() {
        return null;
    }

    default boolean has(Buffs.Kind k) {
        return kind() == k || with() == k;
    }
}
