package hubapidrift.mixin;

import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import java.util.Collections;
import java.util.List;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Battle Tower reads a battle queue Cobblemon no longer has.
 *
 * <p>{@code BattleTowerManager.isBossStartupStillInitializing} calls
 * {@code PokemonBattle.getAfterDispatches()}, and <b>no class in Cobblemon 1.8.4 mentions
 * {@code afterDispatches} at all</b> - checked across the whole jar, and {@code PokemonBattle}
 * extends {@code Object}, so there is no supertype it could be inherited from. That makes it a
 * {@code NoSuchMethodError} every time the tower evaluates whether a boss battle has finished
 * setting up.
 *
 * <p>WHY AN EMPTY LIST AND NOT {@code getDispatches()}. The obvious-looking substitute is the
 * surviving queue, and it would even behave identically here - the method is a predicate whose
 * preceding branch already returns true when {@code getDispatches()} is non-empty, so by the
 * time this call is reached that queue is null or empty either way. But "the after-dispatch
 * queue is the dispatch queue" is a claim about Cobblemon's battle model that is not true; the
 * concept was removed, not renamed. Returning an empty list says exactly that, and lets the
 * predicate fall through to the checks that follow (both sides' {@code stillSendingOut}) instead
 * of silently re-answering a question already asked.
 *
 * <p>Redirects both occurrences in the method - the null check and the {@code isEmpty} call.
 */
@Mixin(targets = "battle.tower.battle.BattleTowerManager", remap = false)
public abstract class BattleTowerDispatchMixin {

    @Redirect(method = "isBossStartupStillInitializing",
              at = @At(value = "INVOKE",
                       target = "Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;"
                                + "getAfterDispatches()Ljava/util/List;"),
              require = 0, remap = false)
    private static List<?> hubapidrift$afterDispatches(PokemonBattle self) {
        return Collections.emptyList();
    }
}
