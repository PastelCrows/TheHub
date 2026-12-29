package hubapidrift.mixin;

import com.cobblemon.mod.common.pokemon.Pokemon;
import net.minecraft.network.chat.MutableComponent;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Battle Extras calls a {@code Pokemon.getDisplayName()} overload that no longer exists.
 *
 * <p>Cobblemon 1.8 gave {@code getDisplayName} a parameter with a Kotlin default value. That
 * removes the no-argument JVM method entirely: 1.8.4 declares only
 * {@code getDisplayName(boolean)} plus the synthetic {@code getDisplayName$default} bridge. So
 * {@code PartyInfoSideRenderer.safePokemonDisplayName} throws {@code NoSuchMethodError}.
 *
 * <p>"safe" in that method's name refers to its FIRST attempt, which reads the nickname
 * reflectively inside a try/catch. The direct call this redirects is the fallback taken when
 * that returns nothing, and it sits outside the handler - verified from the exception table,
 * which covers offsets 14-48 while the call is at 53. Unprotected, so it propagates.
 *
 * <p>Calls {@code getDisplayName(false)} rather than the {@code $default} bridge: that bridge is
 * {@code ACC_SYNTHETIC} and javac refuses to reference synthetic members. {@code false} is not a
 * guess - it is the value {@code getDisplayName$default} itself stores when the argument is
 * absent, read out of its bytecode, so this reproduces the old no-arg behaviour exactly.
 */
@Mixin(targets = "name.modid.client.PartyInfoSideRenderer", remap = false)
public abstract class BattleExtrasDisplayNameMixin {

    @Redirect(method = "safePokemonDisplayName",
              at = @At(value = "INVOKE",
                       target = "Lcom/cobblemon/mod/common/pokemon/Pokemon;getDisplayName()"
                                + "Lnet/minecraft/network/chat/MutableComponent;"),
              require = 0, remap = false)
    private static MutableComponent hubapidrift$displayName(Pokemon self) {
        return self.getDisplayName(false);
    }
}
