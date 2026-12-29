package hubapidrift.mixin;

import com.cobblemon.mod.common.api.pokedex.PokedexEntryProgress;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Same renamed-enum problem, in {@code CobblemonTask.increaseHaveRegistered}. */
@Mixin(targets = "winterwolfsv.cobblemon_quests.tasks.CobblemonTask", remap = false)
public abstract class CobblemonTaskDexMixin {

    @Redirect(method = "increaseHaveRegistered",
              at = @At(value = "FIELD", opcode = 178,   // GETSTATIC
                       target = "Lcom/cobblemon/mod/common/api/pokedex/PokedexEntryProgress;"
                                + "CAUGHT:Lcom/cobblemon/mod/common/api/pokedex/"
                                + "PokedexEntryProgress;"),
              require = 0, remap = false)
    private static PokedexEntryProgress hubapidrift$caught() {
        return PokedexEntryProgress.OWNED;
    }
}
