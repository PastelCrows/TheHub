package hubcobblebase.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Restores the Growth Aura to its pre-1.3.0 output.
 *
 * <p>Cobblebase 1.3.0's {@code Balance & Immersion} pass nerfed it twice over - the changelog
 * line is "Growth Aura nerfed - pulse 3s -> 30s, crops per pulse 2-16 -> 1-3", which is a
 * throughput cut of roughly 50x at proficiency 5.
 *
 * <p>The cooldown and loot-count halves of that same pass were undone through the mod's own
 * mechanisms - {@code cobblebase_job_overrides.json} and a loot-table datapack. This part cannot
 * be: {@code growth_aura.json} is byte-identical between 1.2.0 and 1.3.0, so both numbers live in
 * compiled code and nothing in config or a datapack reaches them.
 *
 * <p>Neither value is read from the changelog. Both came out of the bytecode:
 *
 * <ul>
 *   <li>{@code PULSE_INTERVAL} is {@code private static final long} with a ConstantValue, so it
 *       is inlined at its use site: {@code ldc2_w 60} in 1.2.0's {@code tick}, {@code ldc2_w 600}
 *       in 2.0.1's. 60 ticks is the 3 seconds the changelog describes. It is the only long
 *       constant inside {@code tick} (the 1200 of {@code STALE_TTL_TICKS} is used by
 *       {@code cleanupStale}), so the constant match is unambiguous.</li>
 *   <li>{@code getCropsPerPulse} is a {@code tableswitch} over proficiency 1-5. 1.2.0 returned
 *       2 / 4 / 6 / 10 / 16 with a default of 2; 1.3.0 onward returns 1 / 1 / 2 / 2 / 3 with a
 *       default of 1.</li>
 * </ul>
 *
 * <p>Deliberately NOT touched: {@code STALE_TTL_TICKS}, the scan cache 2.0 added
 * ({@code lastScanTime}), and the {@code growthMultiplier} tuning knob. The multiplier stacks on
 * top of the count this returns, so a player who raises it still gets what they expect; this only
 * moves the base back to where it was.
 */
@Mixin(targets = "notlown.cobblebase.core.executors.GrowthAuraExecutor", remap = false)
public abstract class GrowthAuraMixin {

    /** 600 ticks (30s) back to the 60 ticks (3s) it pulsed at before 1.3.0. */
    @ModifyConstant(method = "tick", constant = @Constant(longValue = 600L),
                    require = 0, remap = false)
    private long hubcobblebase$pulseInterval(long nerfed) {
        return 60L;
    }

    /**
     * Pre-1.3.0 crops per pulse, by proficiency. Returns through the callback so the original
     * {@code tableswitch} never runs; the default arm (2) covers anything outside 1-5, matching
     * 1.2.0 rather than clamping.
     */
    @Inject(method = "getCropsPerPulse", at = @At("HEAD"), cancellable = true,
            require = 0, remap = false)
    private void hubcobblebase$cropsPerPulse(int proficiency, CallbackInfoReturnable<Integer> cir) {
        int crops;
        switch (proficiency) {
            case 1:  crops = 2;  break;
            case 2:  crops = 4;  break;
            case 3:  crops = 6;  break;
            case 4:  crops = 10; break;
            case 5:  crops = 16; break;
            default: crops = 2;  break;
        }
        cir.setReturnValue(crops);
    }
}
