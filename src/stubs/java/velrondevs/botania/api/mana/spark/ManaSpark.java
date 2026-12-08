package velrondevs.botania.api.mana.spark;

import velrondevs.botania.api.item.SparkEntity;
import velrondevs.botania.api.mana.ManaReceiver;

/** СТАБ для компіляції (лише потрібні нам методи). Справжній клас — у Botania Revived 2.0.4. */
public interface ManaSpark extends SparkEntity {
    SparkAttachable getAttachedTile();

    ManaReceiver getAttachedManaReceiver();

    void registerTransfer(ManaSpark spark);
}
