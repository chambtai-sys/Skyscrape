# FAQ

**Is Skyscrape still beta?**
No — 2.0.0 is the stable release 🎉 Both beta editions (Python and
PowerShell) merged into this repo.

**Where did Skyscrape-for-PowerShell go?**
Into `powershell/` here. The old repo is a README pointing to this one;
its history stays there.

**Which boards are supported?**
ANSI 47-key area (number/top/home/bottom rows). No ISO/JIS or
split/ergo geometry yet.

**Does the .reg file need admin?**
Yes — it writes the machine-wide Scancode Map; import elevated and
reboot/sign out. It remaps whole keys relative to QWERTY.

**What about .klc?**
It's Microsoft Keyboard Layout Creator source; build it with MSKLC to
get an installable Windows layout with proper shift/AltGr layers.

**How accurate is the ergonomics score?**
It's a documented heuristic (row × finger weights, shift penalty,
same-finger bigrams) over a corpus — great for comparing layouts,
not a medical or lab measurement. Use `--corpus` with your own text.

**Can I design my own layout?**
Yes: `skyscrape init "Mine" --from colemak`, edit the JSON, then
view/analyze/compare/compile it. See [[Layout Format]].

**Who made Skyscrape?**
Perseu, originally with Jules (Google Labs). 2.0.0 is Project P.J
rescue #6/#7 — Peace, Jules 🖐😌
