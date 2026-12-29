package hubcobblebase.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * Makes the un-nerfed pasture range the DEFAULT, so it survives a new world.
 *
 * <p>THE PROBLEM THIS EXISTS FOR. Item 54 raised `pastureRangeMax` from 10 to 24 to undo
 * Cobblebase 1.3.0's clamping of every active job's radius - gatherer and builder lose 24 blocks
 * of reach down to 10, harvester and irrigator 20 down to 10. But `GeneralSettings` persists to
 * <b>{@code <world>/cobblebase_general.json}</b>, and {@code load} returns early when that file
 * does not exist, falling back to the values compiled into the Kotlin default-argument
 * constructor.
 *
 * <p>This instance is used with a <b>fresh test world every session</b>. So the fix written into
 * one save was being thrown away on every launch, and the nerf came back each time. The file
 * edit was correct and almost worthless.
 *
 * <p>Changing the compiled default is the right level to fix it: a world that HAS a settings
 * file still loads from it, and an admin changing the slider in game still wins, because both
 * of those paths assign the field rather than relying on the default.
 *
 * <p>Targets the synthetic default-argument constructor by its exact descriptor - the one taking
 * a trailing {@code int} mask and {@code DefaultConstructorMarker} - and 24 is the largest
 * {@code searchRadius} any active job declares in {@code data/cobblebase/skills/*.json}
 * (gatherer and builder), so nothing is clamped below its own JSON value.
 *
 * <p>Verified before shipping: an int constant of 10 occurs <b>exactly once</b> inside that
 * constructor. The other pushes are the discord URL, two {@code iconst_1}, {@code iconst_5},
 * two {@code iconst_0}, {@code bipush 6}, and the bit-mask values 1/2/4/8/16/32/64/128 - none of
 * which is 10. So the match is unambiguous.
 */
@Mixin(targets = "notlown.cobblebase.core.GeneralSettings$Settings", remap = false)
public abstract class PastureRangeDefaultMixin {

    @ModifyConstant(
            method = "<init>(Ljava/lang/String;ZZIIIIIILkotlin/jvm/internal/DefaultConstructorMarker;)V",
            constant = @Constant(intValue = 10), require = 0, remap = false)
    private static int hubcobblebase$pastureRangeMaxDefault(int nerfed) {
        return 24;
    }
}
