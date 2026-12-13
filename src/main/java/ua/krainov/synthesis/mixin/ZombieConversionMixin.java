package ua.krainov.synthesis.mixin;

import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.monster.Zombie;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Зомбі завжди заражають жителя, а не вбивають.
 * Ванілла на «Нормальній» складності кидає монетку (50%) — тут монетка завжди «заразити»,
 * як на «Важкій». На «Легкій»/«Мирній» ванілла не заражає взагалі — не змінюємо.
 */
@Mixin(Zombie.class)
public abstract class ZombieConversionMixin {
    @Redirect(method = "killedEntity", remap = false,
            at = @At(value = "INVOKE", target = "Lnet/minecraft/util/RandomSource;nextBoolean()Z", remap = false))
    private boolean synthesis$alwaysConvert(RandomSource random) {
        return false;
    }
}
