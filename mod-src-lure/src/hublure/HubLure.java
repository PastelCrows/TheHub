package hublure;

import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * A permanent, craftable block that heavily raises Cobblemon spawn density around itself.
 *
 * <p>THE REQUEST, verbatim: "we've got the mega torch mod I think from kewzs pack... why don't we
 * just make our own custom version of one of them that heavily increases spawns in a specific
 * area, give it a custom crafting recipe, boom, throw one of those in the area we build the farm,
 * anywhere, and it bumps the spawn rates". Item 68 - a month of fighting Cobblemon's spawn rules
 * trying to build an ordinary mob farm.
 *
 * <p>WHY A BLOCK AND NOT A CONFIG EDIT. The obvious route is raising the global
 * {@code pokemonPerChunk} from 1.0, and it was deliberately rejected: it multiplies wild spawns
 * across the entire world to fix one 20-block square. A lure block gives the farm its density
 * without touching anywhere else.
 *
 * <p>WHY THIS IS NOT REVERSE ENGINEERING. Cobblemon already ships this block - it is the Poke
 * Snack. Reading {@code PokeSnackBlockEntity} gave the whole design, and more usefully gave a
 * public factory that does the hard part:
 *
 * <pre>
 *   Context ctx = new PokeSnackSpawnerFactory.Context(
 *       serverLevel, pos, horizontalRadius, verticalRadius, maxPokemonPerChunk, name, baitEffects);
 *   FixedAreaSpawner spawner = PokeSnackSpawnerFactory.INSTANCE.create(ctx);
 *   spawner.run(new SpawnCause(spawner, nearestPlayer), count);
 * </pre>
 *
 * That is the exact sequence {@code PokeSnackBlockEntity.attemptSpawn} uses, read out of its
 * bytecode rather than guessed. Going through the factory means we inherit Cobblemon's own spawn
 * pool, bucket weights and influence builders for free - so a lured spawn obeys every biome,
 * light, weather and structure condition the normal pipeline does. It is dense, not lawless.
 *
 * <p>THE DIFFERENCE FROM A POKE SNACK. Three things, and only three:
 * <ul>
 *   <li><b>It is permanent.</b> A Poke Snack tracks {@code amountSpawned} and expires. This does
 *       not, which is the entire point for a farm.</li>
 *   <li><b>Bigger area.</b> 12 blocks horizontal against the Snack's 8.</li>
 *   <li><b>Higher density.</b> {@link #MAX_POKEMON_PER_CHUNK} against the Snack's config value of
 *       2.0 and the world's 1.0.</li>
 * </ul>
 *
 * <p>API SURFACE VERIFIED BEFORE WRITING ANY OF THIS, because Kotlin API drift has cost this
 * project five crashes already:
 * <ul>
 *   <li>{@code FixedAreaSpawner} has a <b>real 8-arg JVM constructor</b>, not only the synthetic
 *       default-argument one - so javac can reach it. (We use the factory anyway.)</li>
 *   <li>{@code BlockEntityType.BlockEntitySupplier} is <b>package-private</b>, which is why there
 *       is no BlockEntity here. Found by the compiler, not by guessing - see {@link LureBlock}.</li>
 *   <li>{@code FixedAreaSpawner.run(SpawnCause, Integer)} is {@code getZoneInput} +
 *       {@code runForArea} in one call. Confirmed in bytecode.</li>
 *   <li>{@code SpawnCause}'s 2-arg constructor {@code checkNotNullParameter}s <b>only</b>
 *       {@code spawner}. The entity is genuinely nullable, so a lure can fire with no player at
 *       all. We still prefer a nearby player - see {@link LureBlock}.</li>
 * </ul>
 *
 * <p>TUNING. The three numbers below are compiled in rather than config-driven, on purpose: a
 * NeoForge {@code ModConfigSpec} is more API surface to get wrong, and this mod's whole value is
 * that it compiles and works. Change a constant and re-run
 * {@code python tools/build_mod.py hublure}. See {@code NOTES.md}.
 */
@Mod(HubLure.MODID)
public final class HubLure {

    public static final String MODID = "hublure";

    // ---- the three tunables -------------------------------------------------------------

    /**
     * Pokemon per chunk inside the lure's area. The world default is <b>1.0</b> and a Poke Snack
     * uses <b>2.0</b>.
     *
     * <p>This is a DENSITY CAP, not a rate: {@code Spawner.calculateSpawnActionsForArea} counts
     * entities already nearby and declines to exceed the cap. So raising it does not spawn faster
     * forever - it raises the ceiling of how many may stand around at once. 8.0 over a 25x25
     * footprint is roughly 2.4 chunks, so on the order of twenty Pokemon resident in the farm.
     *
     * <p>If a farm feels starved, raise this before touching anything else. If the server starts
     * to hurt, this is the first thing to lower.
     */
    public static final float MAX_POKEMON_PER_CHUNK = 8.0F;

    /** Horizontal reach of the spawn area. A Poke Snack uses 8. */
    public static final int HORIZONTAL_RADIUS = 12;

    /** Vertical reach. A Poke Snack uses 8. Kept equal to the Snack so overhangs behave. */
    public static final int VERTICAL_RADIUS = 8;

    // ---- registries ---------------------------------------------------------------------

    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MODID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MODID);

    public static final DeferredBlock<LureBlock> LURE_BEACON =
            BLOCKS.registerBlock(
                    "lure_beacon",
                    LureBlock::new,
                    BlockBehaviour.Properties.of()
                            .mapColor(MapColor.COLOR_PURPLE)
                            .strength(3.0F, 6.0F)
                            .sound(SoundType.AMETHYST)
                            // lit, because a block that boosts spawns should not also be a dark
                            // spot that spawns hostiles on top of itself
                            .lightLevel(state -> 10)
                            .requiresCorrectToolForDrops());

    public static final DeferredItem<net.minecraft.world.item.BlockItem> LURE_BEACON_ITEM =
            ITEMS.registerSimpleBlockItem("lure_beacon", LURE_BEACON, new Item.Properties());

    public HubLure(IEventBus bus) {
        BLOCKS.register(bus);
        ITEMS.register(bus);
    }

    /**
     * Logged once, not per failure. A spawn that throws every two seconds for every lure on the
     * server would otherwise fill the log faster than anything else in the pack - and the first
     * occurrence carries all the information the hundredth does.
     */
    private static boolean reported;

    static synchronized void spawnFailed(Throwable t) {
        if (reported) {
            return;
        }
        reported = true;
        org.slf4j.LoggerFactory.getLogger(MODID).warn(
                "lure spawn attempt failed; lures keep ticking and will retry. "
                + "Reported once per session.", t);
    }
}
