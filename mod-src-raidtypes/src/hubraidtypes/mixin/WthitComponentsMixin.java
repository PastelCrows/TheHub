package hubraidtypes.mixin;

import hubraidtypes.TypeStrip;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * Raid den type-strip width for the wthit tooltip integration.
 *
 * <p>Targeted by string so Cobblemon Raid Dens does not need to be on the compile classpath,
 * and so the mixin is simply skipped when the mod - or the wthit tooltip mod it integrates
 * with - is absent.
 */
@Mixin(targets = "com.necro.raid.dens.common.compat.wthit.RaidCrystalComponents", remap = false)
public abstract class WthitComponentsMixin {

    @ModifyConstant(method = "getElementalTypeIcon", constant = @Constant(intValue = 324),
                    require = 1, remap = false)
    private static int hubraidtypes$stripWidth(int original) {
        return TypeStrip.width(original);
    }
}
