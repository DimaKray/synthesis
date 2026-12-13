package ua.krainov.synthesis.mixin;

import net.minecraft.core.Holder;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Електрична броня IC2 (нано, квантова, гравічестплейт, сонячні шоломи й броня IC2R Addons) забороняє
 * зачарування: isEnchantable → false, а зачаровуваність матеріалу 0. Дозволяємо: стіл і ковадло
 * накладають чари, які дозволяють теги minecraft:enchantable/* (KubeJS у збірці).
 * Без IC2 mixin просто не застосовується (required=false).
 */
@Mixin(targets = "ic2.core.item.armor.ItemArmorElectric", remap = false)
public abstract class IC2ElectricArmorMixin extends ArmorItem {
    private IC2ElectricArmorMixin(Holder<ArmorMaterial> material, Type type, Properties properties) {
        super(material, type, properties);
    }

    @Inject(method = "isEnchantable", at = @At("HEAD"), cancellable = true, remap = false)
    private void synthesis$enchantable(ItemStack stack, CallbackInfoReturnable<Boolean> cir) {
        cir.setReturnValue(true);
    }

    @Override
    public int getEnchantmentValue() {
        int v = super.getEnchantmentValue();
        return v > 0 ? v : 15;
    }
}
