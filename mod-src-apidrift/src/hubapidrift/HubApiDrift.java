package hubapidrift;

import net.neoforged.fml.common.Mod;

/**
 * Two mods in this pack are compiled against Cobblemon members that no longer exist.
 *
 * <p>Neither shows up in any static check - jar metadata is consistent and
 * {@code validate_instance} passes clean. It is the BYTECODE that names members Cobblemon
 * 1.8.x removed, so the failure is a {@code NoSuchFieldError} / {@code NoSuchMethodError} at
 * the moment the code path first runs, not at load.
 */
@Mod("hubapidrift")
public class HubApiDrift {
    public HubApiDrift() {
    }
}
