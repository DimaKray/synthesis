package ua.krainov.synthesis.compat.jade;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.neoforge.fluids.FluidStack;
import snownee.jade.api.BlockAccessor;
import snownee.jade.api.IBlockComponentProvider;
import snownee.jade.api.IServerDataProvider;
import snownee.jade.api.ITooltip;
import snownee.jade.api.config.IPluginConfig;
import ua.krainov.synthesis.SynthesisMod;
import ua.krainov.synthesis.blockentity.AltarBlockEntity;
import ua.krainov.synthesis.compat.ModCompat;

/** Вівтарі (Злиття і Капіталізму): мана, джерело, рідина, прогрес ритуалу. Енергію Jade показує сам. */
enum AltarProvider implements IBlockComponentProvider, IServerDataProvider<BlockAccessor> {
    INSTANCE;

    private static final ResourceLocation UID = ResourceLocation.fromNamespaceAndPath(SynthesisMod.MODID, "altar");

    @Override
    public void appendServerData(CompoundTag data, BlockAccessor accessor) {
        if (!(accessor.getBlockEntity() instanceof AltarBlockEntity<?> altar)) return;
        data.putInt("mana", altar.getMana());
        data.putInt("source", altar.getSource());
        FluidStack fluid = altar.getTank().getFluid();
        if (!fluid.isEmpty()) {
            data.putString("fluid", BuiltInRegistries.FLUID.getKey(fluid.getFluid()).toString());
            data.putInt("fluidAmount", fluid.getAmount());
        }
        data.putInt("progress", altar.getProgressPercent());
        data.putBoolean("crafting", altar.isCrafting());
    }

    @Override
    public void appendTooltip(ITooltip tooltip, BlockAccessor accessor, IPluginConfig config) {
        CompoundTag data = accessor.getServerData();
        if (!data.contains("mana")) return;
        if (data.getBoolean("crafting")) {
            int progress = data.getInt("progress");
            JadeBars.bar(tooltip, progress, 100, Component.translatable("jade.synthesis.progress", progress),
                    JadeBars.PROGRESS, JadeBars.PROGRESS_DARK);
        }
        if (ModCompat.BOTANIA) {
            int mana = data.getInt("mana");
            JadeBars.bar(tooltip, mana, AltarBlockEntity.MANA_CAPACITY, Component.translatable("jade.synthesis.mana",
                    JadeBars.num(mana), JadeBars.num(AltarBlockEntity.MANA_CAPACITY)), JadeBars.MANA, JadeBars.MANA_DARK);
        }
        if (ModCompat.ARS_NOUVEAU) {
            int source = data.getInt("source");
            JadeBars.bar(tooltip, source, AltarBlockEntity.SOURCE_CAPACITY, Component.translatable("jade.synthesis.source",
                    JadeBars.num(source), JadeBars.num(AltarBlockEntity.SOURCE_CAPACITY)), JadeBars.SOURCE, JadeBars.SOURCE_DARK);
        }
        if (data.contains("fluid")) {
            ResourceLocation id = ResourceLocation.tryParse(data.getString("fluid"));
            Fluid fluid = id == null ? null : BuiltInRegistries.FLUID.get(id);
            Component name = fluid == null ? Component.literal("?") : fluid.getFluidType().getDescription();
            int amount = data.getInt("fluidAmount");
            JadeBars.bar(tooltip, amount, AltarBlockEntity.TANK_CAPACITY, Component.translatable("jade.synthesis.fluid",
                    name, JadeBars.num(amount), JadeBars.num(AltarBlockEntity.TANK_CAPACITY)), JadeBars.FLUID, JadeBars.FLUID_DARK);
        }
    }

    @Override
    public ResourceLocation getUid() {
        return UID;
    }
}
