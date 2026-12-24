# Character Voice Pack & Converter Tools (VODKA v0.9.2)
**Created by PREDATOR** *(built in collaboration with Google AI)*

Lightweight, non-destructive character voice conversion tools (`VVPK` `.pack` & `dialogue.bin`) and portable drop-in configurations for **VODKA v0.9.2** and **Protagonist Swap**—mirroring Vicki's lightweight architecture so Mandy's RVC voice lines run straight from `mods\` without modifying `vodka.exe` or rebuilding 20 GB base game `.rpf` archives.

## Download Voice Packs (Gofile Mirror) Ready to Play!
* **[Download Both Voice Packs — Gofile Folder](https://gofile.io/d/r8uYLUF9)**
  * **`1-Mandy-Voice-Player-Ready.zip`** (`549 MB`) — Drop-in Mandy voice pack (`mandy-voice.dll`, `mandy-voice.ini` with `archive=auto`, and `mandy-voice.pack` with 38,515 matched lines).
  * **`2-Vicki-Voice-Player-Ready.zip`** (`638 MB`) — Standalone drop-in Vicki voice pack (`vicki-voice.dll`, `vicki-voice.ini` with `archive=auto`, and `vicki-voice.pack`) for side-by-side comparison or standalone use.

## Quick Install (Players)
1. Extract `mandy-voice.dll`, `mandy-voice.ini`, and `mandy-voice.pack` (or the `vicki-voice.*` equivalents) into your `mods\` folder next to `vodka.exe`. *(Keep only one voice `.dll` in `mods\` at a time.)*
2. Launch the game, open the **F5** Protagonist Swap menu, select **Mandy** or **Vicki**, and set **Vicki voice = Off** in F5 so built-in hooks do not collide.
3. To revert to Lucia's original voice, simply move the voice `.dll` out of `mods\`.

> **Note:** Both the **Mandy** and **Vicki** voice packs replace **Lucia's** dialogue lines only (**Jason** keeps his original voice).

## Custom Character Conversion (`build_mandy_pack.py`)
To build a drop-in `VVPK` `.pack` for any other RVC-converted character voice set:
```bash
python build_mandy_pack.py --name mandy --originals path/to/originals --voices path/to/new_voices --template-dir path/to/base_vicki --rpf "Game/pack/story000/story000.rpf" --out "VODKA/mods"
```

---

> **Upstream Credits & Sources:** Built upon [Sweet-Victory/protagonist-swap-mod](https://github.com/Sweet-Victory/protagonist-swap-mod) (F5 swap menu & voice gate), [Sweet-Victory/vicki-mod](https://github.com/Sweet-Victory/vicki-mod) (standalone `VVPK` loader), [Apolinario/vicki-love](https://git.gtahub.st/Apolinario/vicki-love) (`dialogue.bin` / `vicki-pack` tooling), and JoJohanse's RVC `mandy6` voice conversion release.

---

<p align="center">
  <sub>Compiled by PREDATOR • Built in collaboration with Google AI • Non-destructive modding pipeline for VODKA v0.9.2 • Code & documentation only (no copyrighted game assets included)</sub>
</p>
