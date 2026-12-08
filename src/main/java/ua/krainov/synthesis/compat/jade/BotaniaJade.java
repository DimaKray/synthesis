package ua.krainov.synthesis.compat.jade;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import snownee.jade.api.BlockAccessor;
import snownee.jade.api.IBlockComponentProvider;
import snownee.jade.api.IServerDataProvider;
import snownee.jade.api.ITooltip;
import snownee.jade.api.IWailaClientRegistration;
import snownee.jade.api.IWailaCommonRegistration;
import snownee.jade.api.config.IPluginConfig;
import ua.krainov.synthesis.SynthesisMod;
import ua.krainov.synthesis.compat.botania.GreatManaPoolBlock;
import ua.krainov.synthesis.compat.botania.GreatManaPoolBlockEntity;

/** Jade для машин Ботанії (лише якщо Ботанія встановлена): мана Великого басейну. */
final class BotaniaJade {
    static void register(IWailaCommonRegistration registration) {
        registration.registerBlockDataProvider(PoolProvider.INSTANCE, GreatManaPoolBlockEntity.class);
    }

    static void registerClient(IWailaClientRegistration registration) {
        registration.registerBlockComponent(PoolProvider.INSTANCE, GreatManaPoolBlock.class);
    }

    enum PoolProvider implements IBlockComponentProvider, IServerDataProvider<BlockAccessor> {
        INSTANCE;

        private static final ResourceLocation UID = ResourceLocation.fromNamespaceAndPath(SynthesisMod.MODID, "great_mana_pool");

        @Override
        public void appendServerData(CompoundTag data, BlockAccessor accessor) {
            if (accessor.getBlockEntity() instanceof GreatManaPoolBlockEntity pool) {
                data.putInt("mana", pool.getCurrentMana());
                data.putInt("capacity", pool.getCapacity());
            }
        }

        @Override
        public void appendTooltip(ITooltip tooltip, BlockAccessor accessor, IPluginConfig config) {
            CompoundTag data = accessor.getServerData();
            if (!data.contains("mana")) return;
            int mana = data.getInt("mana");
            int capacity = data.getInt("capacity");
            JadeBars.bar(tooltip, mana, capacity, Component.translatable("jade.synthesis.mana",
                    JadeBars.num(mana), JadeBars.num(capacity)), JadeBars.MANA, JadeBars.MANA_DARK);
        }

        @Override
        public ResourceLocation getUid() {
            return UID;
        }
    }

    private BotaniaJade() {}
}
