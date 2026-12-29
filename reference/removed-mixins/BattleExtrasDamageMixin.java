package hubapidrift.mixin;

import com.cobblemon.mod.common.api.types.ElementalType;
import com.cobblemon.mod.common.battles.ai.strongBattleAI.AIUtility;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Battle Extras calls a Kotlin file facade that Cobblemon has since refactored away.
 *
 * <p>{@code BattleMessageSubscriber.getTypeEffectivenessMultiplier} invokes
 * {@code StrongBattleAIKt.getDamageMultiplier} - the synthetic class Kotlin generates for
 * top-level functions declared in {@code StrongBattleAI.kt}. Cobblemon 1.8 moved that helper
 * into a new {@code battles/ai/strongBattleAI/} package, so {@code StrongBattleAI} still exists
 * but {@code StrongBattleAIKt} does not, and the call is a {@code NoClassDefFoundError}.
 *
 * <p>Worse than the display-name drift: {@code getTypeEffectivenessMultiplier} has <b>no
 * exception table at all</b>, and it runs off battle messages - so every battle that reports
 * effectiveness hits it.
 *
 * <p>The replacement has the identical signature, {@code (ElementalType, ElementalType)D}; only
 * its home changed, from a static on the facade to an instance method on the
 * {@code AIUtility} Kotlin object. Resolution of an {@code invokestatic} is lazy, so redirecting
 * the instruction before it ever executes avoids the error rather than catching it.
 */
@Mixin(targets = "name.modid.client.BattleMessageSubscriber", remap = false)
public abstract class BattleExtrasDamageMixin {

    @Redirect(method = "getTypeEffectivenessMultiplier",
              at = @At(value = "INVOKE",
                       target = "Lcom/cobblemon/mod/common/battles/ai/StrongBattleAIKt;"
                                + "getDamageMultiplier"
                                + "(Lcom/cobblemon/mod/common/api/types/ElementalType;"
                                + "Lcom/cobblemon/mod/common/api/types/ElementalType;)D"),
              require = 0, remap = false)
    private static double hubapidrift$damageMultiplier(ElementalType attacking,
                                                       ElementalType defending) {
        return AIUtility.INSTANCE.getDamageMultiplier(attacking, defending);
    }
}
