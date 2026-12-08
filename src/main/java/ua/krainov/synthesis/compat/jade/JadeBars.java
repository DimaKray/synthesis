package ua.krainov.synthesis.compat.jade;

import net.minecraft.network.chat.Component;
import snownee.jade.api.ITooltip;
import snownee.jade.api.ui.BoxStyle;
import snownee.jade.api.ui.IElementHelper;

/** Смужки в плашці Jade (як у Ботанії/Jade для енергії). */
final class JadeBars {
    static final int MANA = 0xFF2FA8E0;
    static final int MANA_DARK = 0xFF1A6A99;
    static final int SOURCE = 0xFFB65CE8;
    static final int SOURCE_DARK = 0xFF6E2C96;
    static final int FLUID = 0xFF3F76E4;
    static final int FLUID_DARK = 0xFF27488C;
    static final int PROGRESS = 0xFF62C462;
    static final int PROGRESS_DARK = 0xFF3A7A3A;

    static void bar(ITooltip tooltip, long value, long max, Component text, int color, int color2) {
        IElementHelper helper = IElementHelper.get();
        float ratio = max <= 0 ? 0 : (float) Math.min(1.0, (double) value / max);
        tooltip.add(helper.progress(ratio, text, helper.progressStyle().color(color, color2).textColor(-1),
                BoxStyle.getNestedBox(), true));
    }

    static String num(long n) {
        return String.format("%,d", n);
    }

    private JadeBars() {}
}
