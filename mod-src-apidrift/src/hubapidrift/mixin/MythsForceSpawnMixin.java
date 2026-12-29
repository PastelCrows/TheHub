package hubapidrift.mixin;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Stops MythsAndLegends' key items crashing on Cobblemon 1.8.
 *
 * <p>THE BREAK. {@code ForceSpawningUtils.forceSpawnInternal} is built on Cobblemon's old
 * spawning pipeline: {@code PlayerSpawner.getMatchingSpawns}, {@code PlayerSpawner.chooseBucket},
 * {@code SpawnDetail.getBucket}, {@code BestSpawnerConfig.getBuckets}, and the
 * {@code api/spawning/SpawnBucket} class itself. Cobblemon 1.8 did not rename any of that - it
 * <b>replaced the pipeline</b> with {@code SpawningZoneInput}, {@code SpawningSelector},
 * {@code FlatSelector} and {@code SpawnSelectionData}, and deleted {@code SpawnBucket} outright.
 * Nothing in the 1.8.4 jar mentions it.
 *
 * <p>WHY IT MATTERS. This is not an admin corner. {@code forceSpawnInternal} is reached from
 * {@code KeyItem}, {@code ZygardeCubeBundleItem} and the mod's commands - a key item's entire
 * purpose is to force-spawn a legendary, so using one is a {@code NoClassDefFoundError}.
 * MythsAndLegends 1.9.0 is the newest build and still ships this.
 *
 * <p>WHY A GUARD AND NOT A PORT. Bridging a removed method is a {@code @Redirect}; bridging a
 * removed <i>pipeline</i> means reimplementing "pick a spawn matching this key item" against an
 * API whose selection model changed shape. That is a feature reimplementation, and one that
 * cannot be verified without using a key item in game. Shipping a few hundred speculative lines
 * into a path that currently throws would trade a loud failure for a silent wrong one.
 *
 * <p>So this converts the crash into a refusal. Every reference to the dead API lives inside
 * {@code forceSpawnInternal} and its one lambda - the public entry points,
 * {@code executeSpawnAction} and {@code isSpawnDetailForKeyItem} are all clean - so cancelling
 * at HEAD means the broken bytecode never executes. The rest of the mod, which is the bulk of
 * it, is untouched: its items, blocks, structures and ordinary datapack-driven legendary spawns
 * all still work.
 *
 * <p>The check is a {@code Class.forName} on the deleted class, so this is <b>self-disabling</b>:
 * if a future MythsAndLegends is rebuilt for 1.8, or a Cobblemon build restores
 * {@code SpawnBucket}, the lookup succeeds and the original method runs untouched.
 *
 * <p>Not a parity item, incidentally - Kewz's server does not run MythsAndLegends at all. His
 * legendary content is {@code legendarymonuments} (121 registry ids), raid dens and
 * {@code faismythicalmonstrosities}.
 */
@Mixin(targets = "com.github.d0ctorleon.mythsandlegends.utils.ForceSpawningUtils", remap = false)
public abstract class MythsForceSpawnMixin {

    private static final String DELETED = "com.cobblemon.mod.common.api.spawning.SpawnBucket";

    /** Tri-state cache: 0 unknown, 1 present, -1 gone. Avoids a lookup per key-item use. */
    private static int hubapidrift$bucketState = 0;

    private static boolean hubapidrift$pipelineIntact() {
        if (hubapidrift$bucketState == 0) {
            try {
                Class.forName(DELETED, false, MythsForceSpawnMixin.class.getClassLoader());
                hubapidrift$bucketState = 1;
            } catch (Throwable t) {
                hubapidrift$bucketState = -1;
            }
        }
        return hubapidrift$bucketState == 1;
    }

    @Inject(method = "forceSpawnInternal", at = @At("HEAD"), cancellable = true,
            require = 0, remap = false)
    private static void hubapidrift$guardForceSpawn(
            Level level, ServerPlayer player, String species, boolean a, boolean b,
            CommandSourceStack source, ItemStack stack,
            CallbackInfoReturnable<InteractionResult> cir) {
        if (hubapidrift$pipelineIntact()) {
            return;
        }
        // Tell whoever triggered it, rather than failing mutely - a key item that does nothing
        // and says nothing reads as a lost item.
        Component msg = Component.literal(
                "This item's force-spawn needs Cobblemon's old spawning API, which 1.8 removed. "
                        + "Disabled to prevent a crash; the item was not consumed.");
        if (player != null) {
            player.displayClientMessage(msg, false);
        } else if (source != null) {
            source.sendFailure(msg);
        }
        cir.setReturnValue(InteractionResult.FAIL);
    }
}
