package velrondevs.botania.api.item;

import net.minecraft.core.BlockPos;
import net.minecraft.world.item.DyeColor;

/** СТАБ для компіляції. Справжній клас — у Botania Revived 2.0.4. */
public interface SparkEntity {
    BlockPos getAttachPos();

    DyeColor getNetwork();

    void setNetwork(DyeColor color);
}
