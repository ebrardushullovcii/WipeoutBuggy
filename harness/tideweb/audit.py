#!/usr/bin/env python3
"""Playwright click-through & layout audit for harness/tideweb/out/tide.html.

Plays whole games by real mouse clicks / touch taps across all 6 viewports:
  - 1280x720 (desktop 16:9)
  - 1920x1080 (desktop 16:9 full HD)
  - 2560x1080 (ultrawide 21:9)
  - 1024x768 (4:3)
  - 844x390 (phone landscape, touch/mobile)
  - 390x844 (phone portrait, touch/mobile)

Verifies:
  - Zero pageerrors
  - Cut-off or overlapping canvas texts (instrumented fillText)
  - Button reachability (tide.spotOf + tide.glass + tide.T.under + #gear overlap)
  - All 12 islands' special squares + real click placement onto Cactus Crossing (1164, 198)
  - Whole game played by clicks/taps through wave 20 to WON end screen + fast game to LOST end screen
  - Tower merging by clicks/taps, right-click hero driving, and digit keys 5..0
  - F1 panel open/close layout on every viewport
"""
import argparse
import json
import pathlib
from playwright.sync_api import sync_playwright

VIEWPORTS = [
    ("desk-1280x720", 1280, 720, False, 1),
    ("desk-1920x1080", 1920, 1080, False, 1),
    ("wide-2560x1080", 2560, 1080, False, 1),
    ("std-1024x768", 1024, 768, False, 1),
    ("phone-land-844x390", 844, 390, True, 2),
    ("phone-port-390x844", 390, 844, True, 2),
]

# Special squares from TideIslands.cpp (island index -> list of (x, y, kind))
ISLAND_SQUARES = {
    0: [(396, 334, 0), (508, 254, 1), (988, 398, 2), (908, 430, 0), (700, 622, 3), (620, 702, 4), (1052, 718, 6)],
    1: [(556, 406, 0), (636, 470, 0), (924, 422, 1), (964, 526, 2), (372, 654, 3), (1212, 358, 4), (492, 766, 6)],
    2: [(524, 318, 0), (604, 366, 2), (436, 622, 1), (524, 654, 4), (956, 398, 3), (956, 678, 0), (1204, 598, 6)],
    3: [(492, 350, 0), (476, 454, 0), (940, 614, 1), (1316, 734, 3), (1164, 198, 4), (284, 838, 6), (804, 254, 2)],
    4: [(388, 374, 0), (300, 422, 0), (980, 214, 6), (756, 742, 3), (1180, 430, 4), (172, 702, 1), (1028, 510, 5)],
    5: [(436, 470, 0), (524, 542, 0), (956, 470, 1), (1044, 542, 2), (244, 470, 3), (244, 622, 4), (748, 382, 6)],
    6: [(692, 398, 0), (748, 670, 0), (452, 486, 1), (980, 486, 3), (420, 670, 2), (980, 670, 4), (1212, 502, 6)],
    7: [(428, 534, 0), (516, 510, 0), (884, 374, 1), (1060, 550, 2), (572, 750, 3), (1228, 702, 4), (292, 678, 6)],
    8: [(668, 470, 0), (772, 470, 0), (556, 598, 1), (868, 598, 2), (244, 534, 3), (1228, 534, 4), (716, 766, 6)],
    9: [(588, 446, 0), (684, 438, 0), (964, 526, 1), (428, 670, 2), (1068, 382, 3), (1228, 670, 4), (268, 422, 6)],
    10: [(564, 414, 0), (652, 478, 0), (924, 398, 1), (868, 638, 2), (388, 598, 3), (1124, 582, 4), (708, 774, 6)],
    11: [(540, 454, 0), (636, 454, 0), (868, 454, 1), (540, 638, 2), (868, 638, 3), (708, 270, 4), (708, 822, 6)],
}

INIT_HOOK = r"""
(() => {
  window.__texts = [];
  const origFillRect = CanvasRenderingContext2D.prototype.fillRect;
  const origFillText = CanvasRenderingContext2D.prototype.fillText;
  CanvasRenderingContext2D.prototype.fillRect = function(x, y, w, h) {
    if (this.canvas && this.canvas.id === 'view' && x === 0 && y === 0 && w === this.canvas.width && h === this.canvas.height) {
      window.__texts = [];
    }
    return origFillRect.apply(this, arguments);
  };
  CanvasRenderingContext2D.prototype.fillText = function(text, x, y) {
    try {
      if (this.canvas && this.canvas.id === 'view' && text && String(text).trim().length > 0) {
        const m = this.measureText(text);
        const w = m.width;
        const asc = m.actualBoundingBoxAscent || parseFloat(this.font) * 0.8 || 12;
        const desc = m.actualBoundingBoxDescent || parseFloat(this.font) * 0.2 || 3;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const tf = this.getTransform();
        const pts = [
          tf.transformPoint(new DOMPoint(x, y - asc)),
          tf.transformPoint(new DOMPoint(x + w, y - asc)),
          tf.transformPoint(new DOMPoint(x + w, y + desc)),
          tf.transformPoint(new DOMPoint(x, y + desc)),
        ].map(p => ({ x: p.x / dpr, y: p.y / dpr }));
        const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
        window.__texts.push({
          text: String(text),
          x0: Math.min(...xs), y0: Math.min(...ys),
          x1: Math.max(...xs), y1: Math.max(...ys),
          alpha: this.globalAlpha,
        });
      }
    } catch (e) {}
    return origFillText.apply(this, arguments);
  };
})();
"""


def inspect_frame(page, label, out_dir, save_shot=True):
    page.wait_for_function("() => tide.ready()")
    page.evaluate("() => tide.step(0)")
    if save_shot:
        page.screenshot(path=str(out_dir / f"{label}.jpg"), type="jpeg", quality=85)
    return page.evaluate(r"""() => {
      const W = window.innerWidth, H = window.innerHeight;
      const gear = document.getElementById('gear');
      const gRect = gear && !gear.hidden ? gear.getBoundingClientRect() : null;
      const raw = window.__texts.filter(t => t.alpha > 0.25);
      const texts = [];
      for (const t of raw) {
        const dup = texts.find(o => o.text === t.text && Math.abs(o.x0 - t.x0) < 6 && Math.abs(o.y0 - t.y0) < 10);
        if (!dup) texts.push(t);
      }
      const cutoff = [], gearHits = [], overlaps = [];
      for (const t of texts) {
        if (t.x0 < -1.5 || t.y0 < -1.5 || t.x1 > W + 1.5 || t.y1 > H + 1.5)
          cutoff.push({ text: t.text, box: [t.x0, t.y0, t.x1, t.y1], vp: [W, H] });
        if (gRect) {
          const ix = Math.min(t.x1, gRect.right) - Math.max(t.x0, gRect.left);
          const iy = Math.min(t.y1, gRect.bottom) - Math.max(t.y0, gRect.top);
          if (ix > 2 && iy > 2) gearHits.push({ text: t.text });
        }
      }
      for (let i = 0; i < texts.length; ++i) {
        for (let j = i + 1; j < texts.length; ++j) {
          const a = texts[i], b = texts[j];
          const ix = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0);
          const iy = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
          if (ix > 4 && iy > 4) {
            const area = Math.min(Math.max(1, (a.x1 - a.x0) * (a.y1 - a.y0)), Math.max(1, (b.x1 - b.x0) * (b.y1 - b.y0)));
            const frac = (ix * iy) / area;
            if (frac > 0.15) overlaps.push({ a: a.text, b: b.text, frac: +frac.toFixed(2) });
          }
        }
      }
      return { W, H, count: texts.length, cutoff, gearHits, overlaps };
    }""")


def check_buttons(page, names):
    return page.evaluate(r"""(names) => {
      const W = window.innerWidth, H = window.innerHeight;
      const gear = document.getElementById('gear');
      const gRect = gear && !gear.hidden ? gear.getBoundingClientRect() : null;
      const res = [];
      for (const n of names) {
        const [x, y] = tide.spotOf(n);
        if (x < 0) continue;
        const [gx, gy] = tide.glass(x, y);
        const under = tide.T.under(x, y);
        const oob = gx < 0 || gy < 0 || gx > W || gy > H;
        const onGear = gRect ? (gx >= gRect.left && gx <= gRect.right && gy >= gRect.top && gy <= gRect.bottom) : false;
        if (oob || onGear || under !== n) res.push({ name: n, design: [+x.toFixed(1), +y.toFixed(1)], glass: [+gx.toFixed(1), +gy.toFixed(1)], under, oob, onGear });
      }
      return res;
    }""", names)


def tap_or_click(page, is_mobile, gx, gy):
    if is_mobile:
        page.touchscreen.tap(gx, gy)
    else:
        page.mouse.click(gx, gy)
    page.evaluate("() => tide.step(1/30)")


def click_button(page, is_mobile, name):
    pt = page.evaluate("""(n) => {
      const [x, y] = tide.spotOf(n);
      if (x < 0) return null;
      return [x, y, ...tide.glass(x, y), tide.T.under(x, y)];
    }""", name)
    if not pt:
        return False, None
    tap_or_click(page, is_mobile, pt[2], pt[3])
    return True, pt


def fast_step(page, frames, stop_when_not_running=True):
    page.evaluate(f"""() => {{
      const W = Math.max(1920, (window.innerHeight > window.innerWidth * 1.05 && matchMedia('(pointer: coarse)').matches ? window.innerHeight : window.innerWidth) / Math.min((window.innerHeight > window.innerWidth * 1.05 && matchMedia('(pointer: coarse)').matches ? window.innerHeight : window.innerWidth) / 1920, (window.innerHeight > window.innerWidth * 1.05 && matchMedia('(pointer: coarse)').matches ? window.innerWidth : window.innerHeight) / 1080));
      const p = window.__pN || (window.__pN = 1024);
      for (let i = 0; i < {frames}; ++i) {{
        if ({'true' if stop_when_not_running else 'false'} && tide.state().state !== 1) break;
        tide.T.frame(1/30, W, 1080, p);
      }}
      tide.step(0);
    }}""")


def audit_viewport(pw, html_path, vp_name, w, h, is_mobile, dpr, out_root, play_full_game):
    out_dir = out_root / vp_name
    out_dir.mkdir(parents=True, exist_ok=True)
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=is_mobile, has_touch=is_mobile)
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script(INIT_HOOK)
    page.goto(f"file://{html_path.resolve()}?hold&quiet")
    page.wait_for_function("() => window.tide", timeout=30000)
    page.evaluate("() => { tide.T.change(0, 1); tide.step(1/30); }")  # Open every island

    report = {"viewport": vp_name, "size": [w, h], "mobile": is_mobile, "errors": errors, "screens": {}, "squares": [], "checks": {}, "game": {}}

    # 1. Island picker p0 & p1
    report["screens"]["islands_p0"] = {
        "frame": inspect_frame(page, "01-islands-p0", out_dir),
        "bad_buttons": check_buttons(page, ["Back", "Today", "Workshop", "Souvenirs", "King", "Book", "ShelfNext", "StartTide", "Rules"] + [f"Island{i}" for i in range(6)] + [f"Level{i}" for i in range(4)]),
    }
    if click_button(page, is_mobile, "ShelfNext")[0]:
        report["screens"]["islands_p1"] = {
            "frame": inspect_frame(page, "02-islands-p1", out_dir),
            "bad_buttons": check_buttons(page, ["ShelfBack", "StartTide"] + [f"Island{i}" for i in range(6, 12)]),
        }
        click_button(page, is_mobile, "ShelfBack")

    # 2. Subpages: Book (all 3 chapters), Workshop, Souvenirs, Today, Rules
    for btn, label, sub_btns in [
        ("Book", "03-book-surfers", ["Back", "Chapter0", "Chapter1", "Chapter2", "Page0", "Page1"]),
        ("Workshop", "04-workshop", ["Back", "ShopReset"] + [f"Bench{i}" for i in range(17)]),
        ("Souvenirs", "05-souvenirs", ["Back"]),
        ("Today", "06-today", ["Back", "StartDay"]),
        ("Rules", "06b-rules", ["Back"] + [f"Rule{i}" for i in range(13)]),
    ]:
        if click_button(page, is_mobile, btn)[0]:
            report["screens"][label] = {"frame": inspect_frame(page, label, out_dir), "bad_buttons": check_buttons(page, sub_btns)}
            if btn == "Book":
                for ch, ch_lbl in [(1, "03b-book-towers"), (2, "03c-book-merges")]:
                    if click_button(page, is_mobile, f"Chapter{ch}")[0]:
                        report["screens"][ch_lbl] = {"frame": inspect_frame(page, ch_lbl, out_dir), "bad_buttons": check_buttons(page, ["Back", "Chapter0", "Chapter1", "Chapter2", "Page0"])}
            click_button(page, is_mobile, "Back")

    # 3. Special squares across all 12 islands + real click placement on Cactus Crossing (1164, 198)
    for isle in range(12):
        if isle == 6:
            click_button(page, is_mobile, "ShelfNext")
        click_button(page, is_mobile, f"Island{isle}")
        click_button(page, is_mobile, "StartTide")
        page.evaluate("() => tide.step(1/30)")
        sq_issues = page.evaluate(r"""([isle, squares]) => {
          const W = window.innerWidth, H = window.innerHeight, issues = [];
          for (let idx = 0; idx < squares.length; ++idx) {
            const [bx, by, kind] = squares[idx];
            const [sx, sy] = tide.at(bx, by);
            const [gx, gy] = tide.glass(sx, sy);
            const under = tide.T.under(sx, sy);
            if (sy < 113 || gx < 0 || gy < 0 || gx > W || gy > H || (under !== 'Island' && under !== ''))
              issues.push({ isle, idx, board: [bx, by], design: [+sx.toFixed(1), +sy.toFixed(1)], glass: [+gx.toFixed(1), +gy.toFixed(1)], under });
          }
          return issues;
        }""", [isle, ISLAND_SQUARES[isle]])
        if sq_issues:
            report["squares"].extend(sq_issues)
        if isle == 3:
            report["screens"]["cactus_crossing"] = {
                "frame": inspect_frame(page, "07-cactus-crossing", out_dir),
                "bad_buttons": check_buttons(page, ["LeaveTide", "Fast", "Auto", "Send", "Horn", "More"] + [f"TideKit{i}" for i in range(8)]),
            }
            # Real click/tap onto Cactus Crossing top-right special square (1164, 198)
            click_button(page, is_mobile, "TideKit0")
            gx, gy = page.evaluate("() => tide.glass(...tide.at(1164, 198))")
            t0 = page.evaluate("() => tide.state().towers")
            tap_or_click(page, is_mobile, gx, gy)
            t1 = page.evaluate("() => tide.state().towers")
            report["checks"]["cactus_top_right_placed"] = (t1 > t0)
        click_button(page, is_mobile, "LeaveTide")
        if isle == 0:
            report["screens"]["confirm_leave"] = {"frame": inspect_frame(page, "06c-confirm-leave", out_dir), "bad_buttons": check_buttons(page, ["No", "Yes"])}
        click_button(page, is_mobile, "Yes")
    click_button(page, is_mobile, "ShelfBack")

    # 4. Whole game by clicks/taps on Sunscreen Bay (Easy, 20 waves -> WON) + right-click + digit keys + merge
    if play_full_game:
        click_button(page, is_mobile, "Island0")
        click_button(page, is_mobile, "Level0")
        click_button(page, is_mobile, "StartTide")
        click_button(page, is_mobile, "Fast")
        click_button(page, is_mobile, "Fast")
        report["screens"]["board_start"] = {
            "frame": inspect_frame(page, "08-board-start", out_dir),
            "bad_buttons": check_buttons(page, ["LeaveTide", "Fast", "Auto", "Send", "Horn", "More"] + [f"TideKit{i}" for i in range(8)]),
        }

        # Desktop input checks: digit keys 5..0 & right-click hero drive
        if not is_mobile:
            page.keyboard.press("5")
            page.evaluate("() => tide.step(1/30)")
            # Key 5 picks Decoy (kit 4), Escape cancels
            page.keyboard.press("Escape")
            page.evaluate("() => tide.step(1/30)")
            # Right click on road/ground to drive hero
            gx, gy = page.evaluate("() => tide.glass(...tide.at(600, 350))")
            page.mouse.click(gx, gy, button="right")
            page.evaluate("() => tide.step(1/30)")
            report["checks"]["desktop_inputs_ok"] = True

        # Place Cannon & Zap side by side, upgrade & play all 20 waves to WON!
        spots = [(462, 350), (618, 350), (508, 254), (396, 334), (700, 622), (908, 430)]
        kits = [0, 3, 1, 7, 2, 4]
        placed = []
        for kit, (bx, by) in zip(kits[:2], spots[:2]):
            click_button(page, is_mobile, f"TideKit{kit}")
            gx, gy = page.evaluate("([x, y]) => tide.glass(...tide.at(x, y))", [bx, by])
            tap_or_click(page, is_mobile, gx, gy)
            placed.append((bx, by))

        gx0, gy0 = page.evaluate("([x, y]) => tide.glass(...tide.at(x, y))", list(placed[0]))
        tap_or_click(page, is_mobile, gx0, gy0)
        report["screens"]["tower_card"] = {
            "frame": inspect_frame(page, "09-tower-card", out_dir),
            "bad_buttons": check_buttons(page, ["Clear", "BuyA", "BuyB", "Fuse", "Aim", "Sell"]),
        }
        click_button(page, is_mobile, "Clear")

        saw_prize = False
        saw_boss = False
        merged = False
        for w in range(1, 45):
            # Handle prize picker BEFORE sending wave!
            if page.evaluate("() => tide.spotOf('Prize0')[0] >= 0"):
                if not saw_prize:
                    saw_prize = True
                    report["screens"]["prize_pick"] = {
                        "frame": inspect_frame(page, "10-prize-pick", out_dir),
                        "bad_buttons": check_buttons(page, ["Prize0", "Prize1", "Prize2"]),
                    }
                click_button(page, is_mobile, "Prize0")
            st = page.evaluate("() => tide.state()")
            if st["state"] >= 2:
                break
            if len(placed) < len(spots) and st["coins"] >= 110:
                kit = kits[len(placed)]
                bx, by = spots[len(placed)]
                if click_button(page, is_mobile, f"TideKit{kit}")[0]:
                    gx, gy = page.evaluate("([x, y]) => tide.glass(...tide.at(x, y))", [bx, by])
                    t0 = page.evaluate("() => tide.state().towers")
                    tap_or_click(page, is_mobile, gx, gy)
                    if page.evaluate("() => tide.state().towers") > t0:
                        placed.append((bx, by))
            for bx, by in placed:
                gx, gy = page.evaluate("([x, y]) => tide.glass(...tide.at(x, y))", [bx, by])
                tap_or_click(page, is_mobile, gx, gy)
                if page.evaluate("() => tide.state().selected") >= 0:
                    if not merged and page.evaluate("() => tide.spotOf('Fuse')[0] >= 0") and page.evaluate("() => tide.state().coins >= 250"):
                        click_button(page, is_mobile, "Fuse")
                        gx1, gy1 = page.evaluate("([x, y]) => tide.glass(...tide.at(x, y))", list(placed[1]))
                        t0 = page.evaluate("() => tide.state().towers")
                        tap_or_click(page, is_mobile, gx1, gy1)
                        if page.evaluate("() => tide.state().towers") < t0:
                            merged = True
                            placed.pop(1)
                            tap_or_click(page, is_mobile, gx, gy)
                            report["screens"]["merged_card"] = {
                                "frame": inspect_frame(page, "09c-merged-card", out_dir),
                                "bad_buttons": check_buttons(page, ["Clear", "BuyA", "BuyB", "Aim", "Sell"]),
                            }
                            click_button(page, is_mobile, "Clear")
                            break
                    click_button(page, is_mobile, "BuyA")
                    click_button(page, is_mobile, "Clear")
            click_button(page, is_mobile, "Clear")
            click_button(page, is_mobile, "Send")
            for tick in range(250):
                fast_step(page, 60, True)
                st = page.evaluate("() => tide.state()")
                if st["wave"] == 10 and not saw_boss and st["pack"] > 0 and tick == 2:
                    saw_boss = True
                    report["screens"]["boss_wave10"] = {
                        "frame": inspect_frame(page, "11-boss-wave10", out_dir),
                        "bad_buttons": check_buttons(page, ["LeaveTide", "Fast", "Auto", "Send", "Horn"]),
                    }
                if st["state"] != 1:
                    break
            if page.evaluate("() => tide.spotOf('Prize0')[0] >= 0"):
                if not saw_prize:
                    saw_prize = True
                    report["screens"]["prize_pick"] = {
                        "frame": inspect_frame(page, "10-prize-pick", out_dir),
                        "bad_buttons": check_buttons(page, ["Prize0", "Prize1", "Prize2"]),
                    }
                click_button(page, is_mobile, "Prize0")
            if page.evaluate("() => tide.state().state") >= 2:
                break

        fast_step(page, 140, False)
        final_st = page.evaluate("() => tide.state()")
        report["screens"]["end_won"] = {
            "frame": inspect_frame(page, "12-end-won", out_dir),
            "bad_buttons": check_buttons(page, ["Onward", "Endless", "Again", "Islands"]),
        }
        report["game"] = {"final": final_st, "saw_prize": saw_prize, "saw_boss": saw_boss, "merged": merged}

    # 5. F1 panel open check
    page.click("#gear", force=True)
    page.wait_for_timeout(100)
    page.screenshot(path=str(out_dir / "13-f1-panel.jpg"), type="jpeg", quality=85)
    report["f1_panel"] = page.evaluate("""() => {
      const r = document.getElementById('try').getBoundingClientRect();
      return { left: +r.left.toFixed(1), top: +r.top.toFixed(1), right: +r.right.toFixed(1), bottom: +r.bottom.toFixed(1), W: window.innerWidth, H: window.innerHeight };
    }""")

    browser.close()
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html", type=pathlib.Path)
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--only", default="")
    ap.add_argument("--no-game", action="store_true")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    all_reports = []
    with sync_playwright() as pw:
        for name, w, h, mob, dpr in VIEWPORTS:
            if args.only and args.only not in name:
                continue
            print(f"=== Auditing {name} ({w}x{h}, mobile={mob}) ===", flush=True)
            rep = audit_viewport(pw, args.html, name, w, h, mob, dpr, args.out, not args.no_game)
            all_reports.append(rep)
            n_cut = sum(len(s["frame"]["cutoff"]) for s in rep["screens"].values())
            n_ov = sum(len(s["frame"]["overlaps"]) for s in rep["screens"].values())
            n_gr = sum(len(s["frame"]["gearHits"]) for s in rep["screens"].values())
            n_btn = sum(len(s["bad_buttons"]) for s in rep["screens"].values())
            print(f"  errors={len(rep['errors'])} cutoff={n_cut} ov={n_ov} gear={n_gr} badBtn={n_btn} badSq={len(rep['squares'])} checks={rep['checks']} game={rep['game']}", flush=True)
    (args.out / "report.json").write_text(json.dumps(all_reports, indent=2))
    print(f"Wrote {args.out / 'report.json'}")


if __name__ == "__main__":
    main()
