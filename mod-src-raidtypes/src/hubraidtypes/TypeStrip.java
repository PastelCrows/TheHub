package hubraidtypes;

/**
 * Width of the elemental type sheet at the 18px scale the raid-den tooltips use.
 *
 * <p>Same root cause as hubtypesheet, different consumer and different icon size. Cobblemon
 * Raid Dens hardcodes <b>324</b> - eighteen 18px icons - for the type strip it draws in Jade
 * and WTHIT tooltips. Gravels Extended Battles raises the type count to 31, so the real strip
 * is 558 wide and every icon after the first samples the wrong place.
 *
 * <p>Derived from the registry rather than hardcoded, for the same reason as hubtypesheet:
 * 18*18=324 and 31*18=558 both fall out of {@code typeCount * 18}, so the number does not go
 * stale the next time a mod adds a type. Kewz hardcoded 558.
 */
public final class TypeStrip {

    private static final int ICON_PX = 18;

    private TypeStrip() {
    }

    public static int width(int original) {
        try {
            int types = com.cobblemon.mod.common.api.types.ElementalTypes.all().size();
            return types > 0 ? types * ICON_PX : original;
        } catch (Throwable t) {
            return original;
        }
    }
}
