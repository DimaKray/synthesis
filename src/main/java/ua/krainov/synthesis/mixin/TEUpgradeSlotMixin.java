package ua.krainov.synthesis.mixin;

import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Виправлення бага Thaumic Energistics Modern 0.7.14: слоти покращень ($2) і мережевого
 * інструмента ($3) у меню шин питають інвентар за номером слота в МЕНЮ (Slot.index, 36+),
 * а не в інвентарі (0..3) → ArrayIndexOutOfBounds і краш при будь-якому кліку/перетягуванні.
 * Контейнер слота — toContainer() того ж інвентаря, тож canPlaceItem робить ту саму перевірку
 * з правильним номером. Без Thaumic Energistics мікcин просто не застосовується.
 */
@Mixin(targets = {
        "dev.eugheist.thaumicenergistics.menu.PartMenu$2",
        "dev.eugheist.thaumicenergistics.menu.PartMenu$3"
}, remap = false)
public abstract class TEUpgradeSlotMixin {
    @Inject(method = "mayPlace", at = @At("HEAD"), cancellable = true, remap = false)
    private void synthesis$fixSlotIndex(ItemStack stack, CallbackInfoReturnable<Boolean> cir) {
        Slot self = (Slot) (Object) this;
        cir.setReturnValue(self.container.canPlaceItem(self.getContainerSlot(), stack));
    }
}
