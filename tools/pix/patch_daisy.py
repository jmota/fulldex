"""Apply the Pix Gen 7 display changes to the pinned PokeDaisy 1.7.2 source."""
from pathlib import Path
import shutil
import sys

root = Path(sys.argv[1])
overlay = root / "libretro/n3ds/pk_n3ds_overlay.cpp"
source = overlay.read_text(encoding="utf-8")

def change(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f"Unexpected PokeDaisy source: {old!r}")
    source = source.replace(old, new)

change('#include "pk_n3ds_overlay.h"', '#include "pk_n3ds_overlay.h"\n#include "pix_adaptive_touch.h"\n#include "pix_touch_content.h"')
change("bool floatingByHand = false, floatingAuto = false;", """bool floatingByHand = false, floatingAuto = false;
PixAdaptiveTouch pixTouch;
int pixContent = 0;
bool pix_gen7()
{
    return cart && (cart->title == N3dsTitle::Sun || cart->title == N3dsTitle::Moon ||
                    cart->title == N3dsTitle::UltraSun || cart->title == N3dsTitle::UltraMoon);
}""")
change("int canvas_h() { return shell.settings.statusBar && !companionShown ? windowH - pd_status_bar_height(windowH) : windowH; }",
       """int canvas_h() { return shell.settings.statusBar && !companionShown ? windowH - pd_pix_status_bar_height(windowH) : windowH; }""")
change("    if (mode == DS_ONE && scene == N3dsScene::Screen) mode = DS_SIDE;",
       """    if (mode == DS_ONE && scene == N3dsScene::Screen &&
        (!pix_gen7() || (floatingAuto && !floatingByHand && !(pixContent & PIX_TOUCH_CHOICES)))) mode = DS_SIDE;""")
change("""        if (floatingByHand || floatingAuto) {
            const double th = std::min(h * 0.82, w * 0.94 / TOUCH);
            p.touch = box((w - th * TOUCH) / 2, (h - th) / 2, th * TOUCH, th);
            p.floats = true;
        }""", """        if (floatingByHand || floatingAuto) {
            if (pix_gen7()) {
                // Small manual preview in the bottom-right. Native battle prompts and menus
                // have more room, and stay above the game's dialogue strip.
                const bool battle = scene == N3dsScene::Battle || (pixContent & PIX_TOUCH_CHOICES);
                const double margin = std::max(5.0, h * 0.015);
                const bool fight = reader && reader->battleInput == PD_BATTLE_MOVE;
                const double reserve = !fight && (battle || (reader && reader->fieldHeld)) ? p.top.h * 0.23 : margin;
                const double sw = std::min(w * (fight ? 0.40 : floatingAuto ? 0.46 : 0.26), (p.top.h - reserve - margin) * TOUCH);
                const double sh = sw / TOUCH;
                p.touch = box(p.top.x + p.top.w - sw - margin, p.top.y + p.top.h - reserve - sh, sw, sh);
            } else {
                const double th = std::min(h * 0.82, w * 0.94 / TOUCH);
                p.touch = box((w - th * TOUCH) / 2, (h - th) / 2, th * TOUCH, th);
            }
            p.floats = true;
        }""")
change("""    const bool wants = one && (reader->scene == N3dsScene::Menu || screen);
    if (wants && !floatingByHand) floatingAuto = true;
    else if (!wants) floatingAuto = false;""", """    const bool gen7 = pix_gen7();
    int content = 0;
    const bool haveContent = gen7 && env(PD_ENV_PIX_TOUCH_CONTENT, &content);
    const bool visible = (content & PIX_TOUCH_VISIBLE) != 0;
    // The native Fight page retains Z-Power, disabled-state feedback and L+A
    // move details, including information from the player's own ROM hack.
    const bool nativeMoves = gen7 && reader->scene == N3dsScene::Battle && state == PD_BATTLE_MOVE;
    const bool choice = gen7 && reader->scene == N3dsScene::Battle && state == PD_BATTLE_BUSY &&
                        ((content & PIX_TOUCH_CHOICES) || (reader->pixBattlePrompt && (!haveContent || visible)));
    const bool dedicated = gen7 && reader->scene == N3dsScene::Screen && (!haveContent || visible);
    const bool fieldMenu = reader->scene == N3dsScene::Menu && (!gen7 || !haveContent || visible);
    const bool wants = one && (fieldMenu || screen || nativeMoves || choice || dedicated);
    if (gen7) {
        const bool previous = floatingAuto;
        floatingAuto = pixTouch.update(wants, pointerWas, now) && !floatingByHand;
        if ((previous != floatingAuto || content != pixContent || state != battleWas || reader->scene != was) &&
            std::getenv("PIX_ADAPTIVE_DEBUG"))
            std::fprintf(stderr, "[pix] touch=%d scene=%d battle=%d content=%d prompt=%d\\n",
                         int(floatingAuto), int(reader->scene), int(state), content, int(reader->pixBattlePrompt));
        pixContent = content;
    } else if (wants && !floatingByHand) floatingAuto = true;
    else if (!wants) floatingAuto = false;""")
change("""    floatingByHand = !up;
    floatingAuto = false;
}""", """    if (!pix_move_pieces().empty()) {
        floatingByHand = true;
        floatingAuto = false;
        return;
    }
    floatingByHand = !up;
    if (pix_gen7() && floatingAuto) pixTouch.hide();
    floatingAuto = false;
}""")
change("""    floatingByHand = floatingAuto = false;
    tapper.stop();
    snapshot""", """    floatingByHand = floatingAuto = false;
    pixTouch.reset();
    pixContent = 0;
    tapper.stop();
    snapshot""")
change("""    floatingByHand = floatingAuto = false;
    bossArmed""", """    floatingByHand = floatingAuto = false;
    pixTouch.reset();
    pixContent = 0;
    bossArmed""")
change("add(placed.touch, true, placed.floats ? 110 : 0, placed.floats);",
       "add(placed.touch, true, placed.floats && !pix_gen7() ? 110 : 0, placed.floats);")
change("Places placed;", """Places placed;

struct PixPiece { DsRect src, dst; };
std::vector<PixPiece> pix_move_pieces()
{
    if (!pix_gen7() || !reader || reader->battleInput != PD_BATTLE_MOVE ||
        !floatingAuto || floatingByHand || !(pixContent & PIX_TOUCH_MOVE_LIST) ||
        !placed.floats || placed.touch.w <= 0 || placed.touch.h < 120)
        return {};
    const DsRect& t = placed.touch;
    const double k = t.h / 240.0;
    const int right = t.x + t.w, bottom = t.y + t.h;
    // Source rectangles follow FullDex's native 320x240 move-list regions.
    // They are sampled live from the user's running game, including its cursor,
    // PP, effectiveness labels and Z-Power state.
    const double barW = 178 * k, barH = 222 * k;
    const double top = bottom - barH;
    const double zW = 85 * k, zX = right - barW - zW - 5 * k;
    return {
        {{142,0,178,222}, box(right - barW, top, barW, barH)},
        {{0,16,127,196}, box(zX, top + 22 * k, zW, barH - 22 * k)},
        {{0,211,42,29}, box(zX - 47 * k, bottom - 42 * k, 42 * k, 42 * k)}
    };
}""")
change("""    } else if (!mouseTaken && in.pointerDown && placed.touch.contains(in.pointerX, in.pointerY)) {
        out.touch = true;
        out.touchX = (in.pointerX - placed.touch.x) * 320 / placed.touch.w;
        out.touchY = (in.pointerY - placed.touch.y) * 240 / placed.touch.h;
    }""", """    } else if (!mouseTaken && in.pointerDown) {
        const auto pieces = pix_move_pieces();
        if (!pieces.empty()) {
            for (const auto& p : pieces) {
                if (!p.dst.contains(in.pointerX, in.pointerY)) continue;
                out.touch = true;
                out.touchX = p.src.x + (in.pointerX - p.dst.x) * p.src.w / p.dst.w;
                out.touchY = p.src.y + (in.pointerY - p.dst.y) * p.src.h / p.dst.h;
                break;
            }
        } else if (placed.touch.contains(in.pointerX, in.pointerY)) {
            out.touch = true;
            out.touchX = (in.pointerX - placed.touch.x) * 320 / placed.touch.w;
            out.touchY = (in.pointerY - placed.touch.y) * 240 / placed.touch.h;
        }
    }""")
change("""    const bool inset = placed.touch.w > 0 && placed.top.w > 0 && placed.touch.w < placed.top.w;
    if (shell.settings.swapScreens && !inset)""", """    const auto pieces = pix_move_pieces();
    if (!pieces.empty()) {
        add(placed.top, false, 0, 0);
        for (const auto& p : pieces) {
            add(p.dst, true, 0, 0);
            auto& a = out.at[out.count - 1];
            a.sx = (400 + p.src.x) / 720.0f;
            a.sy = p.src.y / 240.0f;
            a.sw = p.src.w / 720.0f;
            a.sh = p.src.h / 240.0f;
        }
        out.backdrop = shell.settings.sideBars == 0;
        out.dim = companionShown ? 140 : quickShown ? 70 : 0;
        return true;
    }
    const bool inset = placed.touch.w > 0 && placed.top.w > 0 && placed.touch.w < placed.top.w;
    if (shell.settings.swapScreens && !inset)""")
change("""        const bool trainer = reader->wild() == 0;
        const int w = 76, h = 24, gap = 4, x = c->w - 2 * w - gap - 6, y = c->h - 2 * h - gap - 6;""", """        const bool trainer = reader->wild() == 0;
        if (pix_gen7()) {
            const int gap = 3, bw = 52, rowH = 24, fightH = 30;
            const int width = 3 * bw + 2 * gap, x = c->w - width - 6;
            const int y = c->h - rowH - 5;
            const int order[] = {1, 3, 2};
            auto button = [&](int id, int bx, int by, int ww, int hh) {
                const uint32_t color = id == 0 ? 0xE64A83 : faces[id];
                key_face(c, bx, by, ww, hh, id == 3 && trainer ? 0x808890 : color, id == battleAction);
                text_centred(c, bx + 4, by + (hh - 16) / 2, ww - 8, pd_tr(names[id]), 0xF8F8F8, 0x303030);
                battleButtons.push_back({bx, by, ww, hh, id});
            };
            button(0, x, y - fightH - gap, width, fightH);
            for (int i = 0; i < 3; ++i) button(order[i], x + i * (bw + gap), y, bw, rowH);
            if (ball_button()) {
                const int bx = x - rowH - 8;
                key_face(c, bx, y, rowH + 5, rowH, 0x4060A8, battleAction == BALL);
                ui_ball(c, bx + 5, y + (rowH - 8) / 2, true);
                pd_text(c, bx + 18, y + (rowH - 16) / 2, "Y", 0xF8F8F8, 0x303030);
                battleButtons.push_back({bx, y, rowH + 5, rowH, BALL});
            }
            return;
        }
        const int w = 76, h = 24, gap = 4, x = c->w - 2 * w - gap - 6, y = c->h - 2 * h - gap - 6;""")
change("""            if (battleAction == BALL) { if (dx > 0) battleAction = 0; else if (dy > 0) battleAction = 2; }""", """            if (pix_gen7()) {
                const int row[] = {BALL, 1, 3, 2};
                if (dy < 0) battleAction = 0;
                else if (battleAction == 0 && dy > 0) battleAction = 3;
                else if (battleAction != 0 && dx) {
                    int i = 0;
                    while (i < 3 && row[i] != battleAction) ++i;
                    i = std::clamp(i + dx, ball_button() ? 0 : 1, 3);
                    battleAction = row[i];
                }
            } else if (battleAction == BALL) { if (dx > 0) battleAction = 0; else if (dy > 0) battleAction = 2; }""")
# v3: custom moves instead of raw frame crops. Keep the old extraction code
# out of the compiled source; native full panels remain for real game prompts.
start = source.index("struct PixPiece {")
end = source.index("bool one_screen()", start)
source = source[:start] + """int pixInfoIndex = -1;
int64_t pixZUntil = 0;
""" + source[end:]
change("""    const auto pieces = pix_move_pieces();
    if (!pieces.empty()) {
        add(placed.top, false, 0, 0);
        for (const auto& p : pieces) {
            add(p.dst, true, 0, 0);
            auto& a = out.at[out.count - 1];
            a.sx = (400 + p.src.x) / 720.0f;
            a.sy = p.src.y / 240.0f;
            a.sw = p.src.w / 720.0f;
            a.sh = p.src.h / 240.0f;
        }
        out.backdrop = shell.settings.sideBars == 0;
        out.dim = companionShown ? 140 : quickShown ? 70 : 0;
        return true;
    }
""", "")
change("""        const auto pieces = pix_move_pieces();
        if (!pieces.empty()) {
            for (const auto& p : pieces) {
                if (!p.dst.contains(in.pointerX, in.pointerY)) continue;
                out.touch = true;
                out.touchX = p.src.x + (in.pointerX - p.dst.x) * p.src.w / p.dst.w;
                out.touchY = p.src.y + (in.pointerY - p.dst.y) * p.src.h / p.dst.h;
                break;
            }
        } else if (placed.touch.contains(in.pointerX, in.pointerY)) {""",
       """        if (placed.touch.contains(in.pointerX, in.pointerY)) {""")
change("""    if (!pix_move_pieces().empty()) {
        floatingByHand = true;
        floatingAuto = false;
        return;
    }
""", "")
change("""    const bool nativeMoves = gen7 && reader->scene == N3dsScene::Battle && state == PD_BATTLE_MOVE;
    const bool choice = gen7 && reader->scene == N3dsScene::Battle && state == PD_BATTLE_BUSY &&
                        ((content & PIX_TOUCH_CHOICES) || (reader->pixBattlePrompt && (!haveContent || visible)));
    const bool dedicated = gen7 && reader->scene == N3dsScene::Screen && (!haveContent || visible);
    const bool fieldMenu = reader->scene == N3dsScene::Menu && (!gen7 || !haveContent || visible);
    const bool wants = one && (fieldMenu || screen || nativeMoves || choice || dedicated);""",
       """    const bool idle = (content & PIX_TOUCH_IDLE) != 0;
    const bool inBattle = reader->scene == N3dsScene::Battle;
    const bool nativeMoves = gen7 && inBattle && !idle &&
        ((state == PD_BATTLE_MOVE && ((content & PIX_TOUCH_Z_SPECIAL) ||
            (now < pixZUntil && visible && !(content & PIX_TOUCH_MOVE_LIST)))) ||
         (state == PD_BATTLE_BUSY && now < pixZUntil && (content & PIX_TOUCH_Z_SPECIAL)));
    const bool choice = gen7 && inBattle && state == PD_BATTLE_BUSY && !idle &&
                        ((content & (PIX_TOUCH_CHOICES | PIX_TOUCH_LEARN)) ||
                         (!haveContent && reader->pixBattlePrompt));
    const bool dedicated = gen7 && reader->scene == N3dsScene::Screen && !idle && (!haveContent || visible);
    const bool fieldMenu = reader->scene == N3dsScene::Menu && (!gen7 || !haveContent || (visible && !idle));
    const bool wants = one && (fieldMenu || (screen && (!gen7 || !idle)) || nativeMoves || choice || dedicated);
    if (state != PD_BATTLE_MOVE) {
        pixInfoIndex = -1;
        if (state != PD_BATTLE_BUSY) pixZUntil = 0;
    }""")
change("        floatingAuto = pixTouch.update(wants, pointerWas, now) && !floatingByHand;",
       """        // Battle actions and animations must clear the automatic panel promptly.
        // Debounce field menus, and keep real prompts stable while being touched.
        if (inBattle && !wants && !pointerWas) {
            pixTouch.reset();
            floatingAuto = false;
        } else floatingAuto = pixTouch.update(wants, pointerWas, now) && !floatingByHand;""")
change("enum { Tap, WaitFor, Once } kind;", "enum { Tap, WaitFor, Once, Pulse } kind;")
change("""        if (s.kind == Step::Once) {
            down = t - since >= PARTY && t - since < PARTY + TAP;""",
       """        if (s.kind == Step::Pulse) {
            if (state != s.state) { stop(); return; }
            down = t - since < TAP;
            if (t - since >= TAP + GAP) next();
            return;
        }
        if (s.kind == Step::Once) {
            down = t - since >= PARTY && t - since < PARTY + TAP;""")
change("""    } else if (id >= 10 && id < 14 && state == PD_BATTLE_MOVE) {
        tapper.start({{S::Tap, taps->moves[size_t(id - 10)], PD_BATTLE_MOVE}});
    } else if (id == 14 && state == PD_BATTLE_MOVE) {
        tapper.start({{S::Tap, taps->cancel, PD_BATTLE_MOVE}});
    }""", """    } else if (id >= 10 && id < 14 && state == PD_BATTLE_MOVE) {
        pixInfoIndex = -1;
        pixZUntil = 0;
        tapper.start({{S::Tap, taps->moves[size_t(id - 10)], PD_BATTLE_MOVE}});
    } else if (id == 14 && state == PD_BATTLE_MOVE) {
        pixInfoIndex = -1;
        pixZUntil = 0;
        tapper.start({{S::Tap, taps->cancel, PD_BATTLE_MOVE}});
    } else if (pix_gen7() && state == PD_BATTLE_MOVE && id == 15) {
        pixInfoIndex = -1;
        pixZUntil = now + 2200;
        // One touch only: repeatedly touching Z-Power could toggle it back off.
        tapper.start({{S::Pulse, {50, 110}, PD_BATTLE_MOVE}});
    } else if (pix_gen7() && state == PD_BATTLE_MOVE && id >= 20 && id < 24) {
        const int index = id - 20;
        if (shell.battle.battlers[PD_POS_PLAYER_LEFT].moves[index])
            pixInfoIndex = pixInfoIndex == index ? -1 : index;
    }""")
change("""    const int w = 116, h = 34, gap = 4, x = c->w - 2 * w - gap - 6, y = c->h - 2 * h - gap - 6;""",
       """    if (pix_gen7()) {
        // Smaller, fully custom stack, positioned within the actual game canvas.
        const int margin = 6, gap = 3, h = 30;
        const int w = std::clamp(c->w * 22 / 100, 96, 142);
        const int x = c->w - w - margin, y = c->h - (4 * h + 3 * gap) - margin;
        const int zw = 46, zx = x - zw - gap, infoW = 17;
        for (int i = 0; i < 4; ++i) {
            const int id = me.moves[i];
            if (!id) continue;
            const int by = y + i * (h + gap), type = external->move_type(id);
            const uint32_t color = me.pp[i] ? ui_type_color(type) : 0x75808A;
            key_face(c, x, by, w, h, color, battleMove == i);
            pd_text_fit(c, x + infoW + 4, by + 1, w - infoW - 8, external->move(id), 0xFFFFFF, 0x283038);
            int maxPp = 0;
            if (reader->player) for (const auto& m : reader->player->moves)
                if (m.id == id) { maxPp = m.maxPp; break; }
            char pp[20], detail[32];
            if (maxPp > 0) std::snprintf(pp, sizeof pp, "%d/%d", me.pp[i], maxPp);
            else std::snprintf(pp, sizeof pp, "%d PP", me.pp[i]);
            const int power = external->move_power(id);
            const int pct = type >= 0 && foe.species && power > 0 ? pd_type_multiplier_pct(nullptr, type, foe.type1, foe.type2) : 100;
            if (!shell.settings.hideHints && power > 0 && pct != 100)
                std::snprintf(detail, sizeof detail, "%s %gX", pd_type_name(nullptr,type), pct / 100.0);
            else std::snprintf(detail, sizeof detail, "%s", pd_type_name(nullptr,type));
            const int ppw = pd_text_width(pp);
            pd_text_fit(c, x + infoW + 4, by + 14, w - infoW - ppw - 11, detail, 0xFFFFFF, 0x283038);
            pd_text(c, x + w - ppw - 5, by + 14, pp, 0xFFFFFF, 0x283038);
            key_face(c, x + 2, by + 3, infoW, h - 6, 0x397EB7, pixInfoIndex == i);
            text_centred(c, x + 3, by + 6, infoW - 2, "i", 0xFFFFFF, 0x283038);
            battleButtons.push_back({x + 2, by + 3, infoW, h - 6, 20 + i});
            battleButtons.push_back({x + infoW + 2, by, w - infoW - 2, h, 10 + i});
        }
        const int stackH = 4 * h + 3 * gap;
        key_face(c, zx, y, zw, stackH, 0xD5A52A, battleMove == 5);
        text_centred(c, zx + 2, y + stackH / 2 - 19, zw - 4, "Z", 0xFFFFFF, 0x785210);
        text_centred(c, zx + 2, y + stackH / 2 + 3, zw - 4, "POWER", 0xFFFFFF, 0x785210);
        battleButtons.push_back({zx, y, zw, stackH, 15});
        const int backW = 28, backX = zx - backW - gap, backY = c->h - h - margin;
        key_face(c, backX, backY, backW, h, 0x4878C8, battleMove == 4);
        text_centred(c, backX + 2, backY + 7, backW - 4, "B", 0xFFFFFF, 0x283038);
        battleButtons.push_back({backX, backY, backW, h, 14});
        if (pixInfoIndex >= 0 && pixInfoIndex < 4 && me.moves[pixInfoIndex]) {
            const int id = me.moves[pixInfoIndex];
            if (const auto* m = cart->move_data(id)) {
                const int cardW = std::min(c->w - 12, 228), cardH = 100;
                const int cx = c->w - cardW - margin, cy = std::max(4, y - cardH - gap);
                key_face(c, cx, cy, cardW, cardH, ui_type_color(m->type), false);
                pd_text_fit(c, cx + 8, cy + 5, cardW - 16, external->move(id), 0xFFFFFF, 0x283038);
                char stats[64];
                const char* category = m->category == 0 ? "STATUS" : m->category == 1 ? "PHYSICAL" : "SPECIAL";
                if (m->accuracy > 100 || m->accuracy == 0)
                    std::snprintf(stats, sizeof stats, "%s  PWR %d  ACC --", category, m->power);
                else std::snprintf(stats, sizeof stats, "%s  PWR %d  ACC %d", category, m->power, m->accuracy);
                pd_text_fit(c, cx + 8, cy + 21, cardW - 16, stats, 0xFFFFFF, 0x283038);
                const auto desc = cart->move_description(id);
                pd_text_wrap(c, cx + 8, cy + 37, cardW - 16, 14, 4, desc.c_str(), 0xFFFFFF, 0x283038);
            }
        }
        return;
    }
    const int w = 116, h = 34, gap = 4, x = c->w - 2 * w - gap - 6, y = c->h - 2 * h - gap - 6;""")
change("""        if (moves) {
            int to = battleMove;""", """        if (moves && pix_gen7()) {
            if (pixInfoIndex >= 0 && (hit(RETRO_DEVICE_ID_JOYPAD_B) || hit(RETRO_DEVICE_ID_JOYPAD_A))) {
                pixInfoIndex = -1;
            } else {
                if (battleMove < 4) {
                    if (dx < 0) battleMove = 5;
                    if (dy) {
                        int next = std::clamp(battleMove + dy, 0, 3);
                        if (me.moves[next]) battleMove = next;
                    }
                } else if (dx > 0) {
                    if (battleMove == 4) battleMove = 5;
                    else { battleMove = 0; while (battleMove < 3 && !me.moves[battleMove]) ++battleMove; }
                } else if (dx < 0 && battleMove == 5) battleMove = 4;
                if (hit(RETRO_DEVICE_ID_JOYPAD_A)) {
                    if ((keys & bit(RETRO_DEVICE_ID_JOYPAD_L)) && battleMove < 4)
                        battle_press(20 + battleMove);
                    else battle_press(10 + battleMove);
                } else if (hit(RETRO_DEVICE_ID_JOYPAD_B)) battle_press(14);
            }
        } else if (moves) {
            int to = battleMove;""")
change("""    if (hud && !quickShown) {""",
       """    if (pix_gen7() && battle && battle_state() == PD_BATTLE_MOVE && !quickShown)
        k = std::max(1, (h + 160) / 400);
    if (hud && !quickShown) {""")
change("""    pixTouch.reset();
    pixContent = 0;
    tapper.stop();""", """    pixTouch.reset();
    pixContent = 0;
    pixInfoIndex = -1;
    pixZUntil = 0;
    tapper.stop();""")
change("""    pixTouch.reset();
    pixContent = 0;
    bossArmed""", """    pixTouch.reset();
    pixContent = 0;
    pixInfoIndex = -1;
    pixZUntil = 0;
    bossArmed""")
overlay.write_text(source, encoding="utf-8")
shutil.copyfile(Path(__file__).with_name("adaptive_touch.h"), overlay.with_name("pix_adaptive_touch.h"))
shutil.copyfile(Path(__file__).with_name("touch_content.h"), root / "linux/pix_touch_content.h")

def edit(path, old, new):
    p = root / path
    text = p.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError(f"Unexpected source in {path}: {old!r}")
    p.write_text(text.replace(old, new), encoding="utf-8")

edit("linux/pd_env.h", "#define PD_ENV_SET_SCREENS 0x2001E",
     "#define PD_ENV_SET_SCREENS 0x2001E\n#define PD_ENV_PIX_TOUCH_CONTENT 0x2F001")
edit("linux/pd_env.h", "static inline int pd_status_bar_height(int h) { return PD_STATUS_BAR_HEIGHT * pd_status_bar_scale(h); }",
     """static inline int pd_status_bar_height(int h) { return PD_STATUS_BAR_HEIGHT * pd_status_bar_scale(h); }
static inline int pd_pix_status_bar_scale(int h) {
  const int s = h / 320;
  return s < 1 ? 1 : s > 3 ? 3 : s;
}
static inline int pd_pix_status_bar_height(int h) { return PD_STATUS_BAR_HEIGHT * pd_pix_status_bar_scale(h); }""")
edit("linux/main.c", '#include "pd_env.h"', '#include "pd_env.h"\n#include "pix_touch_content.h"')
edit("linux/main.c", "  case PD_ENV_SET_SCREENS: {",
     """  case PD_ENV_PIX_TOUCH_CONTENT:
    if (!data || !coreIsN3ds || !frameCopy || frameCopyW != frameW || frameCopyH != frameH)
      return false;
    *(int *)data = pix_touch_content(frameCopy, frameCopyW, frameCopyH);
    return true;
  case PD_ENV_SET_SCREENS: {""")
edit("linux/main.c", "    statusScale = pd_status_bar_scale(oh);\n    statusH = pd_status_bar_height(oh);",
     """    statusScale = coreIsN3ds ? pd_pix_status_bar_scale(oh) : pd_status_bar_scale(oh);
    statusH = coreIsN3ds ? pd_pix_status_bar_height(oh) : pd_status_bar_height(oh);""")
edit("linux/n3ds/reader.cpp", '#include "reader.h"', '#include "reader.h"\n#include <cstdio>\n#include <cstdlib>')
edit("linux/n3ds/reader.h", "    pd_battle_state battleInput = PD_BATTLE_NONE;",
     "    pd_battle_state battleInput = PD_BATTLE_NONE;\n    bool pixBattlePrompt = false;")
edit("linux/n3ds/reader.cpp", "void N3dsReader::read_battle(bool battleModule) {",
     "void N3dsReader::read_battle(bool battleModule) {\n    pixBattlePrompt = false;")
edit("linux/n3ds/reader.cpp",
     "            else if (menu == 1) battleInput = sub == 3 || sub == 5 ? PD_BATTLE_BAG_OPEN : sub == 2 ? PD_BATTLE_PARTY_OPEN : PD_BATTLE_BUSY;",
     """            else if (menu == 1) {
                battleInput = sub == 3 || sub == 5 ? PD_BATTLE_BAG_OPEN : sub == 2 ? PD_BATTLE_PARTY_OPEN : PD_BATTLE_BUSY;
                pixBattlePrompt = battleInput == PD_BATTLE_BUSY && sub != 0;
            }
            // Record changes, including unknown menu values, to match the next Deck log to screenshots.
            if (std::getenv("PIX_ADAPTIVE_DEBUG")) {
                static int lastMenu = -1, lastSub = -1;
                if (menu != lastMenu || sub != lastSub) {
                    std::fprintf(stderr, "[pix] battle menu=%u sub=%u\\n", unsigned(menu), unsigned(sub));
                    lastMenu = menu; lastSub = sub;
                }
            }""")
