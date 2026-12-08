package ua.krainov.synthesis.compat.botania;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import org.jetbrains.annotations.Nullable;
import velrondevs.botania.api.BotaniaCapabilities;
import velrondevs.botania.api.mana.ManaPool;
import velrondevs.botania.api.mana.ManaReceiver;
import velrondevs.botania.api.mana.spark.ManaSpark;
import velrondevs.botania.api.mana.spark.SparkAttachable;
import velrondevs.botania.api.mana.spark.SparkHelper;
import ua.krainov.synthesis.blockentity.AltarBlockEntity;
import ua.krainov.synthesis.registry.ModBlockEntities;

/**
 * Botania Revived: вівтар приймає ману від мана-розповсюджувачів і через іскру (як Пластина Терри:
 * іскра на вівтарі тягне ману з іскор на басейнах тієї ж мережі-кольору).
 * Викликати лише якщо ModCompat.BOTANIA.
 */
public final class BotaniaCompat {
    public static void registerCapabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(BotaniaCapabilities.MANA_RECEIVER, ModBlockEntities.FUSION_ALTAR.get(),
                (altar, side) -> new AltarManaReceiver(altar));
        event.registerBlockEntity(BotaniaCapabilities.MANA_RECEIVER, ModBlockEntities.CAPITAL_ALTAR.get(),
                (altar, side) -> new AltarManaReceiver(altar));
        event.registerBlockEntity(BotaniaCapabilities.SPARK_ATTACHABLE, ModBlockEntities.FUSION_ALTAR.get(),
                (altar, side) -> new AltarManaReceiver(altar));
        event.registerBlockEntity(BotaniaCapabilities.SPARK_ATTACHABLE, ModBlockEntities.CAPITAL_ALTAR.get(),
                (altar, side) -> new AltarManaReceiver(altar));
        BotaniaMachines.registerCapabilities(event);
    }

    /** Іскра Ботанії, що стоїть на блоці {@code pos} (як шукає її сам басейн Ботанії). */
    @Nullable
    public static ManaSpark sparkAbove(@Nullable Level level, BlockPos pos) {
        if (level == null) return null;
        BlockPos above = pos.above();
        var found = level.getEntitiesOfClass(Entity.class, new AABB(above), e -> e instanceof ManaSpark);
        return found.size() == 1 ? (ManaSpark) found.get(0) : null;
    }

    /**
     * Щотіку з вівтаря: якщо на ньому іскра і мани бракує — просимо іскри на басейнах
     * (тієї ж мережі) передавати ману в нашу іскру. Так само робить Пластина Терри.
     */
    public static void pullFromSparks(AltarBlockEntity<?> altar) {
        Level level = altar.getLevel();
        if (level == null || altar.isManaFull()) return;
        ManaSpark spark = sparkAbove(level, altar.getBlockPos());
        if (spark == null) return;
        BlockPos pos = altar.getBlockPos();
        for (ManaSpark other : SparkHelper.getSparksAround(level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5,
                spark.getNetwork())) {
            if (other != spark && other.getAttachedManaReceiver() instanceof ManaPool) {
                other.registerTransfer(spark);
            }
        }
    }

    /** Обгортка: Botania бачить вівтар як приймач мани і як блок, на який ставиться іскра. */
    private record AltarManaReceiver(AltarBlockEntity<?> altar) implements ManaReceiver, ManaSpace, SparkAttachable {
        @Override
        public int manaSpace() {
            return AltarBlockEntity.MANA_CAPACITY - altar.getMana();
        }

        @Override
        public Level getManaReceiverLevel() {
            return altar.getLevel();
        }

        @Override
        public BlockPos getManaReceiverPos() {
            return altar.getBlockPos();
        }

        @Override
        public int getCurrentMana() {
            return altar.getMana();
        }

        @Override
        public boolean isFull() {
            return altar.isManaFull();
        }

        @Override
        public void receiveMana(int mana) {
            altar.receiveMana(mana);
        }

        @Override
        public boolean canReceiveManaFromBursts() {
            return true;
        }

        @Override
        public boolean canAttachSpark(ItemStack stack) {
            return true;
        }

        @Override
        public int getAvailableSpaceForMana() {
            return Math.max(0, manaSpace());
        }

        @Override
        public ManaSpark getAttachedSpark() {
            return sparkAbove(altar.getLevel(), altar.getBlockPos());
        }

        @Override
        public boolean areIncomingTranfersDone() {
            return altar.isManaFull();
        }
    }

    private BotaniaCompat() {}
}
