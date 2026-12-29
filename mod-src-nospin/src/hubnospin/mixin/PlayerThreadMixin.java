package hubnospin.mixin;

import java.util.concurrent.locks.LockSupport;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Reactive Music's playback thread busy-spins a core.
 *
 * <p>{@code PlayerThread.run()} is a {@code while (!kill)} loop whose body, when there is
 * nothing to play, falls through to {@code goto 0} with no wait anywhere on the path:
 *
 * <pre>
 *    0: aload_0 / getfield kill / ifne exit     &lt;- loop head, every back-edge targets 0
 *   51: ifnull  0                               &lt;- no song resource: straight back round
 *   64: goto    0                               &lt;- no input stream: straight back round
 * </pre>
 *
 * so whenever no song is loaded the thread spins at full speed on one core for as long as the
 * game is open. Kewz's {@code nospin} build parks 2ms at offset 0.
 *
 * <p>Injected on the loop-head read of {@code kill} rather than at HEAD. HEAD runs once at
 * method entry, and Mixin relocates the back-edge labels onto the original first instruction,
 * so a HEAD injection would park a single time and leave the spin intact. The {@code kill}
 * field is read exactly once in this method, at the top of the loop, which makes it the
 * per-iteration hook.
 */
@Mixin(targets = "circuitlord.reactivemusic.PlayerThread", remap = false)
public abstract class PlayerThreadMixin {

    /** 2ms, matching Kewz. Long enough to idle the core, far below any audible gap. */
    private static final long HUBNOSPIN$PARK_NANOS = 2_000_000L;

    /** 180 is GETFIELD. ASM's Opcodes class is not on this build's classpath, and pulling
     *  it in for one constant is not worth a dependency. */
    private static final int HUBNOSPIN$GETFIELD = 180;

    @Inject(method = "run",
            at = @At(value = "FIELD", opcode = HUBNOSPIN$GETFIELD,
                     target = "Lcircuitlord/reactivemusic/PlayerThread;kill:Z"),
            require = 1, remap = false)
    private void hubnospin$throttle(CallbackInfo ci) {
        LockSupport.parkNanos(HUBNOSPIN$PARK_NANOS);
    }
}
