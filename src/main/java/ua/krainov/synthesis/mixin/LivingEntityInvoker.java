package ua.krainov.synthesis.mixin;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** Доступ до protected LivingEntity.dropCustomDeathLoot — лут, який моби кидають у коді, а не з таблиці. */
@Mixin(LivingEntity.class)
public interface LivingEntityInvoker {
    @Invoker(value = "dropCustomDeathLoot", remap = false)
    void synthesis$dropCustomDeathLoot(ServerLevel level, DamageSource source, boolean recentlyHit);
}
