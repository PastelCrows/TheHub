package hubtypesheet.mixin;

import hubtypesheet.TypeSheet;
import me.rufia.fightorflight.client.hud.moveslots.MoveSlotsRender;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

/**
 * Replaces the hardcoded type-sheet width in the move-slots HUD.
 *
 * <p>Both occurrences are in {@code renderMoveSlot} - at bytecode offsets 113 and 218 of the
 * 0.11.1 NeoForge build, each feeding the 11-argument
 * {@code GuiGraphics.blit(ResourceLocation, int, int, int, int, float, float, int, int, int, int)}
 * as its {@code textureWidth}. {@code require = 2} so the build fails loudly if a future
 * version changes the shape rather than silently doing nothing.
 */
@Mixin(MoveSlotsRender.class)
public abstract class MoveSlotsRenderMixin {

    @ModifyConstant(method = "renderMoveSlot", constant = @Constant(intValue = 648), require = 2)
    private static int hubtypesheet$typeSheetWidth(int original) {
        return TypeSheet.width(original);
    }
}
