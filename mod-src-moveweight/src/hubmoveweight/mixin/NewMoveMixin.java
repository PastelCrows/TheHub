package hubmoveweight.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * Datapack-defined moves were invisible to the battle AI.
 *
 * <p>Mega Showdown's {@code NewMove.createMoveTemplate} reads a move's JSON and passes the
 * last {@code MoveTemplate} constructor argument - {@code weight} - as the AI's selection
 * weight. When the JSON omits it, it defaulted to <b>0.0f</b>, and a weight of zero means the
 * move is never chosen. Every custom move added by a datapack was therefore defined, legal,
 * and never used by a wild or trainer Pokemon.
 *
 * <p>This is not a matter of taste. Cobblemon's own {@code Moves} loader builds the identical
 * null-check and defaults the same field to <b>50.0f</b>:
 *
 * <pre>
 *   875: pop
 *   876: ldc_w        // float 50.0f
 *   879: fstore 22
 * </pre>
 *
 * so 50 is Cobblemon's own number and this just makes the datapack path agree with it. Kewz
 * reached the same value in his {@code preservation} build.
 *
 * <p>Targeted as a string so Mega Showdown does not need to be on the compile classpath, and
 * so a missing mod is a no-op rather than a hard dependency. There is exactly one
 * {@code fconst_0} in the method in 1.3.3, and {@code require = 1} keeps it honest.
 */
@Mixin(targets = "com.github.yajatkaul.mega_showdown.utils.datapack.NewMove", remap = false)
public abstract class NewMoveMixin {

    @ModifyConstant(method = "createMoveTemplate", constant = @Constant(floatValue = 0.0F),
                    require = 1, remap = false)
    private float hubmoveweight$defaultWeight(float original) {
        return 50.0F;
    }
}
