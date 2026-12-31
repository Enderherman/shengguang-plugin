package pw.mc1800.sg.jei;

import java.lang.reflect.Method;

/** 认服务端的两种包。服务端的类不在 paper-api 里，开服时反射找一次，之后只比较类。 */
final class Packets {

    private static final String PROTOCOL = "net.minecraft.network.protocol.";
    private static final String NEOFORGE_RECIPES = "neoforge:recipe_content";

    private final Class<?> recipeUpdate;
    private final Class<?> customPayload;
    private final Class<?> rawPayload;
    private final Method payload;
    private final Method id;

    Packets() throws ReflectiveOperationException {
        recipeUpdate = Class.forName(PROTOCOL + "game.ClientboundUpdateRecipesPacket");
        customPayload = Class.forName(PROTOCOL + "common.ClientboundCustomPayloadPacket");
        rawPayload = Class.forName(PROTOCOL + "common.custom.DiscardedPayload");
        payload = customPayload.getMethod("payload");
        id = rawPayload.getMethod("id");
    }

    boolean isRecipeUpdate(Object msg) {
        return msg.getClass() == recipeUpdate;
    }

    boolean isNeoForgeRecipes(Object msg) {
        if (msg.getClass() != customPayload) {
            return false;
        }
        try {
            Object body = payload.invoke(msg);
            return body.getClass() == rawPayload && NEOFORGE_RECIPES.equals(id.invoke(body).toString());
        } catch (ReflectiveOperationException e) {
            return false;
        }
    }
}
