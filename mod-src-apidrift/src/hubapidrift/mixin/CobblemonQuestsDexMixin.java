package hubapidrift.mixin;

import com.cobblemon.mod.common.api.pokedex.PokedexEntryProgress;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Cobblemon Quests reads pokedex enum constants that were renamed.
 *
 * <p>{@code CobblemonQuestsEventHandler.pokeDexChanged} reads
 * {@code PokedexEntryProgress.CAUGHT} once and {@code .ENCOUNTERED} twice. Cobblemon 1.8.4
 * defines only {@code UNREGISTERED, SEEN, OWNED} - CAUGHT became OWNED and ENCOUNTERED became
 * SEEN. Every one of those reads is a {@code NoSuchFieldError} waiting for a quest to check
 * pokedex progress.
 *
 * <p>Redirected rather than value-patched because the field genuinely is not there any more:
 * the instruction exists in the target's bytecode, so Mixin can match and replace it, and
 * nothing ever resolves the missing symbol.
 */
@Mixin(targets = "winterwolfsv.cobblemon_quests.events.CobblemonQuestsEventHandler",
       remap = false)
public abstract class CobblemonQuestsDexMixin {

    @Redirect(method = "pokeDexChanged",
              at = @At(value = "FIELD", opcode = 178,   // GETSTATIC
                       target = "Lcom/cobblemon/mod/common/api/pokedex/PokedexEntryProgress;"
                                + "CAUGHT:Lcom/cobblemon/mod/common/api/pokedex/"
                                + "PokedexEntryProgress;"),
              require = 0, remap = false)
    private static PokedexEntryProgress hubapidrift$caught() {
        return PokedexEntryProgress.OWNED;
    }

    @Redirect(method = "pokeDexChanged",
              at = @At(value = "FIELD", opcode = 178,   // GETSTATIC
                       target = "Lcom/cobblemon/mod/common/api/pokedex/PokedexEntryProgress;"
                                + "ENCOUNTERED:Lcom/cobblemon/mod/common/api/pokedex/"
                                + "PokedexEntryProgress;"),
              require = 0, remap = false)
    private static PokedexEntryProgress hubapidrift$encountered() {
        return PokedexEntryProgress.SEEN;
    }
}
