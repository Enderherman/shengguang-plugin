package pw.mc1800.sg.yinliang;

import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;

/**
 * 服务端内部的「在某处播声音」包，用方法句柄读写，不用依赖服务端源码。
 * 生物的声音（走路、受伤、死亡、攻击）都走这个包：客户端自己不播别的生物的声音。
 */
final class SoundPacket {

    private static final String BASE = "net.minecraft.";

    private final Class<?> type;
    private final MethodHandle make;
    private final MethodHandle sound;
    private final MethodHandle source;
    private final MethodHandle x;
    private final MethodHandle y;
    private final MethodHandle z;
    private final MethodHandle volume;
    private final MethodHandle pitch;
    private final MethodHandle seed;
    private final MethodHandle value;
    private final MethodHandle location;

    SoundPacket() throws ReflectiveOperationException {
        ClassLoader cl = org.bukkit.Bukkit.getServer().getClass().getClassLoader();
        type = Class.forName(BASE + "network.protocol.game.ClientboundSoundPacket", true, cl);
        Class<?> holder = Class.forName(BASE + "core.Holder", true, cl);
        Class<?> src = Class.forName(BASE + "sounds.SoundSource", true, cl);
        Class<?> event = Class.forName(BASE + "sounds.SoundEvent", true, cl);
        MethodHandles.Lookup l = MethodHandles.publicLookup();
        make = generic(l.findConstructor(type, MethodType.methodType(void.class, holder, src,
                double.class, double.class, double.class, float.class, float.class, long.class)));
        sound = generic(l.unreflect(type.getMethod("getSound")));
        source = generic(l.unreflect(type.getMethod("getSource")));
        x = generic(l.unreflect(type.getMethod("getX")));
        y = generic(l.unreflect(type.getMethod("getY")));
        z = generic(l.unreflect(type.getMethod("getZ")));
        volume = generic(l.unreflect(type.getMethod("getVolume")));
        pitch = generic(l.unreflect(type.getMethod("getPitch")));
        seed = generic(l.unreflect(type.getMethod("getSeed")));
        value = generic(l.unreflect(holder.getMethod("value")));
        location = generic(l.unreflect(event.getMethod("location")));
    }

    private static MethodHandle generic(MethodHandle h) {
        return h.asType(h.type().generic());
    }

    boolean is(Object msg) {
        return msg.getClass() == type;
    }

    /** 声音名字，不带 minecraft: 前缀。 */
    String name(Object msg) throws Throwable {
        String s = String.valueOf(location.invoke(value.invoke(sound.invoke(msg))));
        return s.startsWith("minecraft:") ? s.substring(10) : s;
    }

    String category(Object msg) throws Throwable {
        return ((Enum<?>) source.invoke(msg)).name();
    }

    /** 音量超过 1 只是传得更远，近处并不更响，所以先压到 1 再乘。 */
    Object quieter(Object msg, float times) throws Throwable {
        float v = Math.min(1f, (Float) volume.invoke(msg)) * times;
        return make.invoke(sound.invoke(msg), source.invoke(msg), x.invoke(msg), y.invoke(msg), z.invoke(msg), (Object) v, pitch.invoke(msg), seed.invoke(msg));
    }
}
