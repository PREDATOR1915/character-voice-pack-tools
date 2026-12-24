# Character Voice Pack & Converter Tools (VODKA v0.9.2)
**Created by PREDATOR** *(built in collaboration with Google AI)*

Lightweight, non-destructive character voice conversion tools (`VVPK` `.pack` & `dialogue.bin`) and portable drop-in configurations for **VODKA v0.9.2** and **Protagonist Swap**—mirroring Vicki's lightweight architecture so Mandy's RVC voice lines run straight from `mods\` without modifying `vodka.exe` or rebuilding 20 GB base game `.rpf` archives.

## Download Voice Packs (Gofile Mirror) Ready to Play!
* **[Download Both Voice Packs — Gofile Folder](https://gofile.io/d/r8uYLUF9)**
  * **`1-Mandy-Voice-Player-Ready.zip`** (`549 MB`) — Drop-in Mandy voice pack (`mandy-voice.dll`, `mandy-voice.ini` with verified relative paths, `log_level=1`, `log_reads=0`, and `mandy-voice.pack` with 38,515 matched lines).
  * **`2-Vicki-Voice-Player-Ready.zip`** (`638 MB`) — Standalone drop-in Vicki voice pack (`vicki-voice.dll`, `vicki-voice.ini` with verified relative paths, `log_level=1`, `log_reads=0`, and `vicki-voice.pack`) for side-by-side comparison or standalone use.

## Quick Install (Players)
1. Extract `mandy-voice.dll`, `mandy-voice.ini`, and `mandy-voice.pack` (or the `vicki-voice.*` equivalents) into your `mods\` folder next to `vodka.exe`. *(Keep only one voice `.dll` in `mods\` at a time.)*
2. Launch the game. **Protagonist Swap is optional**—both voice packs work standalone right out of the box. *(If you have the **F5** Protagonist Swap mod installed, open the F5 menu and keep **Vicki voice = Off** so built-in hooks do not collide.)*
3. To revert to Lucia's original voice, simply move the voice `.dll` out of `mods\`.

> **Note:** Both the **Mandy** and **Vicki** voice packs replace **Lucia's** dialogue lines only (**Jason** keeps his original voice).

### Clancy Launcher Users
Both `.ini` files default to relative paths (`archive=..\Game\pack\story000\story000.rpf` and `audio_archive=..\Game\audio.rpf`). If you use **Clancy Launcher**, open `mandy-voice.ini` (or `vicki-voice.ini`) and edit the bottom two lines (`archive=` and `audio_archive=`) to point directly to your actual game folder:
```ini
archive=C:\Path\To\Your\Game\pack\story000\story000.rpf
audio_archive=C:\Path\To\Your\Game\audio.rpf
```

## Custom Character Conversion (`Modder-Files-Only/build_mandy_pack.py`)
To build a drop-in `VVPK` `.pack` for any other RVC-converted character voice set using the script inside `Modder-Files-Only/`:
```bash
python Modder-Files-Only/build_mandy_pack.py --name mandy --originals path/to/originals --voices path/to/new_voices --template-dir path/to/base_vicki --rpf "Game/pack/story000/story000.rpf" --out "VODKA/mods"
```
* **`--name` Length Requirement:** `--name` **must be strictly 5 characters** (e.g., `mandy`). The script performs binary `.dll` string patching, so `<5-chars>-voice` (11 characters total) must match the exact byte length of `vicki-voice` (11 characters).
* **`.ini` Template:** The script automatically copies its base `.ini` template from `Modder-Files-Only/vicki-voice.ini` and verifies the `pack=` name.

---

> **Upstream Credits & Sources:** Built upon [Sweet-Victory/protagonist-swap-mod](https://github.com/Sweet-Victory/protagonist-swap-mod) (F5 swap menu & voice gate), [Sweet-Victory/vicki-mod](https://github.com/Sweet-Victory/vicki-mod) (standalone `VVPK` loader), [Apolinario/vicki-love](https://git.gtahub.st/Apolinario/vicki-love) (`dialogue.bin` / `vicki-pack` tooling), and JoJohanse's RVC `mandy6` voice conversion release (originaly 20GBs).

---

<p align="center">
  <sub>Compiled by PREDATOR • Built in collaboration with Google AI • Non-destructive modding pipeline for VODKA v0.9.2 • Code & documentation only (no copyrighted game assets included)</sub>
</p>
