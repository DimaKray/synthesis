package ua.krainov.synthesis.compat.jade;

import snownee.jade.api.IWailaClientRegistration;
import snownee.jade.api.IWailaCommonRegistration;
import snownee.jade.api.IWailaPlugin;
import snownee.jade.api.WailaPlugin;
import ua.krainov.synthesis.block.AltarBlock;
import ua.krainov.synthesis.blockentity.AltarBlockEntity;
import ua.krainov.synthesis.compat.ModCompat;

/**
 * Jade: показує в плашці ману/джерело/рідину вівтарів і ману Великого басейну.
 * Клас завантажується лише якщо Jade встановлений (Jade сам знаходить @WailaPlugin).
 */
@WailaPlugin
public class SynthesisJadePlugin implements IWailaPlugin {
    @Override
    public void register(IWailaCommonRegistration registration) {
        registration.registerBlockDataProvider(AltarProvider.INSTANCE, AltarBlockEntity.class);
        if (ModCompat.BOTANIA) {
            BotaniaJade.register(registration);
        }
    }

    @Override
    public void registerClient(IWailaClientRegistration registration) {
        registration.registerBlockComponent(AltarProvider.INSTANCE, AltarBlock.class);
        if (ModCompat.BOTANIA) {
            BotaniaJade.registerClient(registration);
        }
    }
}
