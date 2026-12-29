package hublure;

import java.util.Collections;
import java.util.List;

import com.cobblemon.mod.common.api.fishing.SpawnBait;
import com.cobblemon.mod.common.api.spawning.SpawnCause;
import com.cobblemon.mod.common.api.spawning.spawner.FixedAreaSpawner;
import com.cobblemon.mod.common.api.spawning.spawner.PokeSnackSpawnerFactory;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/**
 * The Lure Beacon. Raises Cobblemon spawn density in its own area, permanently.
 *
 * <h2>Why there is no BlockEntity</h2>
 *
 * <p>The first draft had one, for a deterministic ticker. It could not be registered:
 * {@code BlockEntityType.Builder.of} takes a {@code BlockEntityType.BlockEntitySupplier}, and in
 * the 1.21.1 srg jar that nested interface is <b>package-private</b> - so no lambda outside
 * {@code net.minecraft.world.level.block.entity} can be passed to it, and the build failed with
 * "BlockEntitySupplier has private access in BlockEntityType".
 *
 * <p>Scheduled ticks turn out to be the better answer anyway, not a workaround:
 *
 * <ul>
 *   <li><b>Deterministic.</b> {@code level.scheduleTick(pos, this, delay)} fires after exactly
 *       that many ticks. {@code randomTick} - which is what the Poke Snack uses - fires on a
 *       per-section lottery governed by the {@code randomTickSpeed} gamerule, so a Snack-style
 *       farm's throughput silently depends on a setting unrelated to this mod. A farm is judged
 *       on predictable rate.</li>
 *   <li><b>Persisted.</b> Scheduled ticks are saved in the chunk's tick list and restored on
 *       load, so a lure keeps working across a restart without any NBT of our own.</li>
 *   <li><b>No state to save.</b> A lure has nothing to remember. A BlockEntity was always
 *       carrying weight it did not need.</li>
 * </ul>
 *
 * <p>The cost is that the spawner object is rebuilt each attempt instead of cached, since there is
 * nowhere to keep it. {@code PokeSnackSpawnerFactory.create} resolves a spawn pool and builds an
 * influence list, so that is real work - but at one attempt every {@link #SPAWN_INTERVAL_TICKS}
 * ticks per block it is far cheaper than a ticking BlockEntity would have been.
 *
 * <h2>How the spawn works</h2>
 *
 * <p>Exactly the sequence {@code PokeSnackBlockEntity.attemptSpawn} uses, read out of its
 * bytecode: build a factory {@code Context}, {@code create} a spawner, wrap it in a
 * {@code SpawnCause}, {@code run} it. Going through Cobblemon's own factory means a lured spawn
 * inherits the real spawn pool, bucket weights and influence builders - so it still obeys every
 * biome, light, weather and structure condition. Dense, not lawless.
 */
public final class LureBlock extends Block {

    /**
     * Ticks between spawn attempts. 40 = two seconds.
     *
     * <p>Less of a throughput dial than it looks: {@link HubLure#MAX_POKEMON_PER_CHUNK} caps how
     * many Pokemon may be resident at once, so a full farm simply declines further attempts.
     * Lowering this makes a farm refill faster after a cull; it does not raise the ceiling.
     */
    private static final int SPAWN_INTERVAL_TICKS = 40;

    /**
     * How far a player may be and still keep the lure running.
     *
     * <p>Why require a player at all, when {@code SpawnCause} accepts a null entity? That was
     * verified - its 2-arg constructor {@code checkNotNullParameter}s only {@code spawner} - so a
     * lure genuinely could fire into an empty world. Two reasons not to:
     *
     * <ul>
     *   <li><b>Performance.</b> A lure in an abandoned base would otherwise run the whole spawn
     *       pipeline forever for nobody. With this check an unattended farm costs one distance
     *       test every two seconds.</li>
     *   <li><b>Level scaling.</b> The factory's influence builders include player-relative level
     *       logic, so handing it a real nearby player is what makes lured Pokemon arrive at
     *       sensible levels.</li>
     * </ul>
     *
     * <p>64 blocks is generous enough for an AFK spot above or beside the farm.
     */
    private static final double ACTIVATION_RANGE = 64.0D;

    /** Spawn attempts per interval. A Poke Snack uses 1 per bite; no reason to differ. */
    private static final int SPAWNS_PER_ATTEMPT = 1;

    public LureBlock(BlockBehaviour.Properties props) {
        super(props);
    }

    /** Start the rhythm when the block is placed. */
    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos,
                           BlockState oldState, boolean movedByPiston) {
        super.onPlace(state, level, pos, oldState, movedByPiston);
        if (!level.isClientSide()) {
            level.scheduleTick(pos, this, SPAWN_INTERVAL_TICKS);
        }
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        // Re-arm FIRST and unconditionally. If this were at the tail, any early return below -
        // or a throw - would silently stop the block forever, and a farm that quietly dies is
        // the worst failure mode this could have.
        level.scheduleTick(pos, this, SPAWN_INTERVAL_TICKS);

        Player player = level.getNearestPlayer(
                pos.getX() + 0.5D, pos.getY() + 0.5D, pos.getZ() + 0.5D,
                ACTIVATION_RANGE, false);
        if (player == null) {
            return;
        }

        try {
            String name = "hublure-" + level.dimension().location() + "-" + pos;
            List<SpawnBait.Effect> baitEffects = Collections.emptyList();

            PokeSnackSpawnerFactory.Context ctx = new PokeSnackSpawnerFactory.Context(
                    level,
                    pos,
                    HubLure.HORIZONTAL_RADIUS,
                    HubLure.VERTICAL_RADIUS,
                    HubLure.MAX_POKEMON_PER_CHUNK,
                    name,
                    baitEffects);

            FixedAreaSpawner spawner = PokeSnackSpawnerFactory.INSTANCE.create(ctx);
            spawner.run(new SpawnCause(spawner, player), Integer.valueOf(SPAWNS_PER_ATTEMPT));
        } catch (Throwable t) {
            // A spawn failure must never take the chunk down. The factory reaches third-party
            // influence code through its influenceBuilders list, and this mod has no business
            // being the thing that crashes a world because some other mod's influence threw.
            // The tick is already re-armed, so a transient failure self-heals.
            HubLure.spawnFailed(t);
        }
    }
}
