package velrondevs.botania.api.mana;

import net.minecraft.world.item.DyeColor;

import java.util.Optional;

/** СТАБ для компіляції. Справжній клас — у Botania Revived 2.0.4. Сигнатури звірені з jar. */
public interface ManaPool extends ManaReceiver {
    boolean isOutputtingPower();

    int getMaxMana();

    Optional<DyeColor> getColor();

    void setColor(Optional<DyeColor> color);
}
