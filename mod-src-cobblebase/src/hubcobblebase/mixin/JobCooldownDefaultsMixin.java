package hubcobblebase.mixin;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import notlown.cobblebase.core.JobConfigOverrides;
import net.minecraft.server.level.ServerLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Seeds the pre-1.3.0 job cooldowns on every world, instead of one saved file.
 *
 * <p>Same problem as {@link PastureRangeDefaultMixin}: item 54 restored twenty job cooldowns
 * into {@code <world>/cobblebase_job_overrides.json}, and this instance gets a brand new test
 * world every session, so the file was being left behind on each launch and the 1.3.0 balance
 * pass came straight back - harvester at 60s instead of 10s, fishing 300s instead of 60s, the
 * twelve finders 300s instead of 240s.
 *
 * <p>A datapack cannot do this. {@code SkillRegistry} loads its definitions with
 * {@code Class.getResourceAsStream("/data/cobblebase/skills/_index.txt")} - the <b>classpath</b>,
 * not Minecraft's resource manager - so {@code data/cobblebase/skills/*.json} in a datapack is
 * never consulted. That was checked before writing anything, having first assumed the opposite.
 *
 * <p>So this uses the mod's own override mechanism, which does apply at runtime. Injecting at
 * the tail of {@code JobConfigOverrides.load} covers both paths: the method returns early when
 * no file exists, and runs to completion when one does, and {@code @At("RETURN")} fires either
 * way.
 *
 * <p>It only fills GAPS. Any skill already carrying an override - from the world file, or set by
 * an admin in game - is left exactly as it is, so this cannot stomp a deliberate choice. The
 * values are the ones 1.2.0 shipped, read out of that build's skill JSON rather than guessed.
 *
 * <p>{@code searchRadius} is passed as null on purpose. For an ACTIVE job
 * {@code SkillRegistry.getEffectiveRadius} ignores the per-job override entirely and reads
 * Pasture Range, so setting it here would be a no-op that merely looked like it worked; the
 * radius is handled by {@link PastureRangeDefaultMixin}. And {@code enabled} must be true -
 * passing false would silently disable the job.
 */
@Mixin(targets = "notlown.cobblebase.core.JobConfigOverrides", remap = false)
public abstract class JobCooldownDefaultsMixin {

    /** skill id -> cooldown in seconds, as shipped by Cobblebase 1.2.0. */
    private static final Map<String, Long> PRE_NERF;

    static {
        Map<String, Long> m = new LinkedHashMap<>();
        m.put("cobblebase:harvester", 10L);          // nerfed to 60
        m.put("cobblebase:fishing", 60L);            // nerfed to 300
        m.put("cobblebase:brew_fuel", 80L);
        m.put("cobblebase:furnace_fuel", 80L);
        m.put("cobblebase:lava_fill", 90L);
        m.put("cobblebase:snow_fill", 90L);
        m.put("cobblebase:water_fill", 90L);
        m.put("cobblebase:guard", 120L);
        for (String f : new String[]{"bal", "bui", "evo", "exp", "food", "hea", "held",
                                     "ore", "see", "smith", "stat", "treasure"}) {
            m.put("cobblebase:finder_" + f, 240L);   // all twelve nerfed to 300
        }
        PRE_NERF = Collections.unmodifiableMap(m);
    }

    @Inject(method = "load", at = @At("RETURN"), require = 0, remap = false)
    private void hubcobblebase$seedCooldowns(ServerLevel world, CallbackInfo ci) {
        JobConfigOverrides o = JobConfigOverrides.INSTANCE;
        for (Map.Entry<String, Long> e : PRE_NERF.entrySet()) {
            try {
                if (o.getOverride(e.getKey()) != null) {
                    continue;                        // the world or an admin already decided
                }
                o.setOverride(e.getKey(), new JobConfigOverrides.JobOverride(
                        e.getValue(), null, true, Collections.<String, Double>emptyMap()));
            } catch (Throwable t) {
                // One bad id must not cost the other nineteen, and must never fail world load.
            }
        }
    }
}
