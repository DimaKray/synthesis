package ua.krainov.synthesis.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Квантова броня IC2 (і покращена з IC2R Addons) має власне getEnchantmentValue() = 0 — даємо 15. */
@Mixin(targets = "ic2.core.item.armor.ItemArmorQuantumSuit", remap = false)
public abstract class IC2QuantumArmorMixin {
    @Inject(method = "getEnchantmentValue", at = @At("HEAD"), cancellable = true, remap = false)
    private void synthesis$enchantValue(CallbackInfoReturnable<Integer> cir) {
        cir.setReturnValue(15);
    }
}
