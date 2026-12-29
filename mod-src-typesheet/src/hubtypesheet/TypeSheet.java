package hubtypesheet;

import com.cobblemon.mod.common.api.types.ElementalTypes;

/**
 * How wide the elemental type sprite sheet actually is.
 *
 * <p>THE BUG. Fight or Flight's {@code MoveSlotsRender.renderMoveSlot} blits type icons out of
 * {@code cobblemon:textures/gui/types.png} and passes the sheet width to
 * {@code GuiGraphics.blit(..., int textureWidth, int textureHeight)} as a hardcoded <b>648</b> -
 * eighteen 36px icons, which is correct for vanilla Cobblemon and only for vanilla Cobblemon.
 *
 * <p>Gravels Extended Battles ships its own {@code types.png} at <b>1116x36</b>, thirty-one
 * icons, and that asset wins. The blit then normalises its U coordinates against a width that
 * is 42% too small, so every type icon in the move-slots HUD samples the wrong part of the
 * sheet. Measured in this pack: Cobblemon's sheet is 648x36, GEB's is 1116x36.
 *
 * <p>Kewz fixed this by recompiling the mod with the constant changed to 1116 - his
 * {@code sheetfix} tag. Hardcoding the new number has the same shape of flaw as the old one:
 * it is right until the type count changes again. The sheet is generated at
 * {@code typeCount * 36}, which holds for both known cases (18*36=648, 31*36=1116), so this
 * asks the registry instead.
 *
 * <p>Falls back to whatever the mod already had if the registry cannot be read, because a
 * slightly wrong icon is better than a crash in a render loop.
 */
public final class TypeSheet {

    /** Each icon is a 36px square; the sheet is one row of them. */
    private static final int ICON_PX = 36;

    private TypeSheet() {
    }

    public static int width(int original) {
        try {
            int types = ElementalTypes.all().size();
            return types > 0 ? types * ICON_PX : original;
        } catch (Throwable t) {
            // Render-loop code: never let this be the thing that takes the client down.
            return original;
        }
    }
}
