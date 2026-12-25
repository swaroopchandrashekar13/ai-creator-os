"""What stands on the engineer's screen: a plain window with the words of his email, as printed in the report (page 157). The window is
ours, and it has no address in it, because the report does not say who it was meant for. One sentence is left out (…): it only names a
colleague. mail.png can be read; mail_far.png is the same before the film has shown the words; desktop.png is after the window closed."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import sys
F = "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf"; f = lambda n, s: ImageFont.truetype(F % n, s)
OUT = sys.argv[1]; W, H = 1280, 1024
TEXT = """In my humble technical opinion, this is the wrong (and bordering on irresponsible) answer from the SSP and Orbiter not to request additional imaging help from any outside source. I must emphasize (again) that severe enough damage (3 or 4 multiple tiles knocked out down to the densification layer) combined with the heating and resulting damage to the underlying structure at the most critical location (viz., MLG door/wheels/tires/hydraulics or the X1191 spar cap) could present potentially grave hazards.

The engineering team will admit it might not achieve definitive high confidence answers without additional images, but, without action to request help to clarify the damage visually, we will guarantee it will not. (…)

Remember the NASA safety posters everywhere around stating, “If it’s not safe, say so”? Yes, it’s that serious."""
def desktop():
    a = Image.new("RGB", (W, H)); d = ImageDraw.Draw(a)
    for y in range(H): k = y / H; d.line([(0, y), (W, y)], (round(44 + 20 * k), round(76 + 24 * k), round(104 + 24 * k)))
    d.rectangle([0, H - 40, W, H], fill=(188, 188, 182)); d.line([(0, H - 40), (W, H - 40)], (232, 232, 228), 2); return a
def window(body):
    a = desktop(); d = ImageDraw.Draw(a); x0, y0, x1, y1 = 0, 0, W, H - 40
    d.rectangle([x0, y0, x1, y1], fill=(222, 221, 214)); d.rectangle([x0, y0, x1, y0 + 44], fill=(52, 74, 110)); d.text((22, 9), "New message", font=f("Bold", 24), fill=(240, 242, 246))
    for k in range(3): x = x1 - 44 - 44 * k; d.rectangle([x, 9, x + 32, 36], fill=(205, 208, 214), outline=(120, 130, 150)); [d.line([(x + 9, 15), (x + 23, 30)], (50, 50, 60), 3), d.line([(x + 23, 15), (x + 9, 30)], (50, 50, 60), 3)] if k == 0 else d.rectangle([x + 9, 15, x + 23, 29], outline=(50, 50, 60), width=2) if k == 1 else d.line([(x + 9, 28), (x + 23, 28)], (50, 50, 60), 3)
    d.rectangle([24, 62, 232, 126], fill=(238, 238, 234), outline=(96, 104, 120), width=3); d.polygon([(48, 80), (48, 108), (90, 94)], fill=(40, 92, 156)); d.text((108, 77), "Send", font=f("Bold", 32), fill=(20, 24, 32))
    for x, s in ((262, "Save"), (372, "Print"), (486, "Attach")): d.text((x, 79), s, font=f("Regular", 27), fill=(96, 98, 104))
    d.rectangle([18, 146, W - 18, y1 - 18], fill=(255, 255, 255), outline=(140, 144, 150), width=2)
    if body:
        g, y = f("Regular", 34), 172
        for p in TEXT.split("\n\n"):
            line = ""
            for w in p.split() + [None]:
                t = (line + " " + (w or "")).strip()
                if w is None or d.textlength(t, font=g) > W - 100: d.text((46, y), line, font=g, fill=(18, 18, 22)); y += 46; line = w or ""
                else: line = t
            y += 26
        print("text ends at", y, "of", y1 - 18)
    return a
a = window(True); a.save(OUT + "/mail.png"); b = a.copy(); r = (20, 148, W - 20, H - 62); b.paste(a.crop(r).filter(ImageFilter.GaussianBlur(7)), r[:2]); b.save(OUT + "/mail_far.png"); desktop().save(OUT + "/desktop.png")
