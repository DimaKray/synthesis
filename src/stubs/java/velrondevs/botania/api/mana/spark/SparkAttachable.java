package velrondevs.botania.api.mana.spark;

import net.minecraft.world.item.ItemStack;

/** СТАБ для компіляції. Справжній клас — у Botania Revived 2.0.4. Сигнатури звірені з jar. */
public interface SparkAttachable {
    boolean canAttachSpark(ItemStack stack);

    default void attachSpark(ManaSpark spark) {}

    int getAvailableSpaceForMana();

    ManaSpark getAttachedSpark();

    boolean areIncomingTranfersDone();
}
