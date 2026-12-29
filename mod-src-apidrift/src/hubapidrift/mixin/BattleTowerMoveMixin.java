package hubapidrift.mixin;

import com.cobblemon.mod.common.api.moves.MoveTemplate;
import com.cobblemon.mod.common.api.moves.categories.DamageCategory;
import com.cobblemon.mod.common.api.types.ElementalType;
import com.cobblemon.mod.common.battles.MoveTarget;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Battle Tower calls a MoveTemplate constructor that no longer exists.
 *
 * <p>{@code BattleTower.registerMoveTemplate} invokes the ELEVEN-argument
 * {@code MoveTemplate.<init>}. Cobblemon 1.8.2 added a trailing {@code float weight} and the
 * constructor now takes twelve, so this is a {@code NoSuchMethodError} the moment the tower
 * registers its moves.
 *
 * <p>Redirects the {@code NEW} so the object is built through the current constructor.
 * {@code weight} is 50.0f, which is Cobblemon's own default in its {@code Moves} loader -
 * the same value and the same reason as hubmoveweight.
 */
@Mixin(targets = "battle.tower.BattleTower", remap = false)
public abstract class BattleTowerMoveMixin {

    @Redirect(method = "registerMoveTemplate",
              at = @At(value = "NEW",
                       target = "(Ljava/lang/String;I"
                                + "Lcom/cobblemon/mod/common/api/types/ElementalType;"
                                + "Lcom/cobblemon/mod/common/api/moves/categories/DamageCategory;"
                                + "D"
                                + "Lcom/cobblemon/mod/common/battles/MoveTarget;"
                                + "DIID[Ljava/lang/Double;)"
                                + "Lcom/cobblemon/mod/common/api/moves/MoveTemplate;"),
              require = 0, remap = false)
    private static MoveTemplate hubapidrift$moveTemplate(
            String name, int num, ElementalType type, DamageCategory category, double power,
            MoveTarget target, double accuracy, int pp, int priority, double critRatio,
            Double[] effectChances) {
        return new MoveTemplate(name, num, type, category, power, target, accuracy, pp,
                                priority, critRatio, effectChances, 50.0F);
    }
}
