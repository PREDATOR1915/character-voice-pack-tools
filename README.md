# Character Voice Pack & Converter Tools (VODKA v0.9.2)

**Created by PREDATOR** (built in collaboration with Google AI)

> **Status Update (Dec 29, 2026):** **Jason (Raul) voice pack** works in gameplay: 36,130 story lines and 5,906 short lines, including phone calls. Cutscenes are still being checked, and jump, hit and damage sounds are not done yet. **Voice Studio** (the in-app line and cutscene editor) is still in testing and is not in this repository yet.

Independent drop-in character voice packs and conversion tools for VODKA v0.9.2, running from `mods\` with zero edits to `vodka.exe` or `Game\pack\story000\story000.rpf`.

- **Mandy Voice Pack (gameplay + cutscenes):** completely standalone and lives inside `mods\` (`mandy-voice.*` + `mandy-cutscenes.*`). Works with or without Protagonist Swap.
- **Vicki Voice Pack (gameplay only):** `2-Vicki-Voice-Player-Ready.zip` works combined with [Sweet-Victory's Protagonist Swap mod](https://github.com/Sweet-Victory/protagonist-swap-mod) or standalone.

📄 [Character Voice Pack Reference (PDF)](Character-Voice-Pack-Reference.pdf)

---

## Part I — For Players

### 1. Download Ready-to-Play Packs

**[Download both voice packs (Gofile folder)](https://gofile.io/d/r8uYLUF9)**

- **`1-Mandy-Voice-Player-Ready.zip` (570 MB):** complete Mandy voice pack (38,515 gameplay lines + 17 story cutscenes / 51 converted stems). Includes `mandy-voice.dll`, `mandy-voice.ini`, `mandy-voice.pack`, `mandy-cutscenes.dll`, `mandy-cutscenes.pack` and the PDF reference.
- **`2-Vicki-Voice-Player-Ready.zip` (638 MB):** gameplay-only Vicki voice pack. Includes `vicki-voice.dll`, `vicki-voice.ini`, `vicki-voice.pack` and the PDF reference. Works combined with Sweet-Victory's Protagonist Swap mod or standalone.

### 2. Install (`mods\`)

1. Extract the mod files (the five `mandy-*` files, or the three `vicki-voice.*` files) directly into the `mods\` folder next to `vodka.exe`. Keep only one gameplay voice `.dll` in `mods\` at a time.
2. Launch the game. Protagonist Swap is optional. If you use Mandy with Sweet-Victory's F5 Protagonist Swap mod installed, set **Vicki voice = Off** in the F5 menu so its built-in Vicki hook does not collide with Mandy.
3. To revert, move the voice `.dll` files (`mandy-voice.dll` and `mandy-cutscenes.dll`, or `vicki-voice.dll`) out of `mods\`. Base game files are never modified.

> **Note:** both voice packs replace Lucia's dialogue lines only. Jason keeps his original voice.

### 3. Alternate Launchers (Clancy Launcher, Darner Native & ReLove)

* **Clancy Launcher:** Both `.ini` files default to relative paths (`..\Game\...`). Open `mandy-voice.ini` (or `vicki-voice.ini`) and set the bottom two lines to your actual game folder:
  ```ini
  archive=C:\Path\To\Your\Game\pack\story000\story000.rpf
  audio_archive=C:\Path\To\Your\Game\audio.rpf
  ```
* **Darner Native (`darner.exe`) + ReLove:** The legacy `mandy-voice.dll` / `vicki-voice.dll` loaders hook `NtReadFile` in `vodka.exe`'s main IAT, which `darner.exe` does not import (`HOOK H2 FAIL import slot not found`).
  * If you play on **Darner Native**, either use the community fork [jackiee/mandylove](https://gtahub.st) (which wraps my `mandy-voice.pack` + `mandy-cutscenes.pack` for Darner Native—remember to back up your saves first), **or** wait for the upcoming **1-file unified `.dll` release**, which auto-detects archives by filename and hooks across both VODKA and Darner Native out of the box.

---

## Part II — For Modders

The scripts, cutscene loader and base `.ini` configs are in [`For Modders (Replicate for Any Character)/`](For%20Modders%20%28Replicate%20for%20Any%20Character%29).

### 1. Gameplay Voice Pack Builder (`lines_voice_tool.py`)

Builds a drop-in VVPK `.pack` for the 38,515 single-character gameplay voice blocks without modifying `vodka.exe` or `story000.rpf`:

```bash
python "For Modders (Replicate for Any Character)/lines_voice_tool.py" --name mandy --originals path/to/originals --voices path/to/new_voices --template-dir path/to/base_vicki --rpf "Game/pack/story000/story000.rpf" --out "VODKA/mods"
```

- **`--name` length:** must be exactly 5 characters (e.g. `mandy`), so `<name>-voice` (11 characters) matches `vicki-voice` for binary `.dll` patching.
- **Template files:** `--template-dir` must contain the base `vicki-voice.dll`, `.ini` and `.pack`. The new `.ini` is generated from that `vicki-voice.ini`.

### 2. Cutscene Dialogue Extractor & MCUT Pack Builder (`cutscene_audio_tool.py`)

Extracts multi-stem RAGE ADAT cutscene containers (`flags=0xFF21` and `flags=0xFF25` across `+0xC0..+0x340` page layouts) and builds non-destructive MCUT cutscene add-ons (`mandy-cutscenes.dll` + `mandy-cutscenes.pack`) loaded in memory from `mods\`:

```bash
# Build an MCUT .pack for mods/ from converted cutscene .opus stems
python "For Modders (Replicate for Any Character)/cutscene_audio_tool.py" build-cutscene-pack --audio-rpf "Game/pack/story000/story000.rpf" --mandy-cutscenes-dir "path/to/story000.cutscenes.rpf" --out-pack "VODKA/mods/mandy-cutscenes.pack"

# Or scan and extract cutscene audio to work with your own WAVs
python "For Modders (Replicate for Any Character)/cutscene_audio_tool.py" scan --audio-rpf "Game/pack/story000/story000.rpf"
python "For Modders (Replicate for Any Character)/cutscene_audio_tool.py" batch-extract --audio-rpf "Game/pack/story000/story000.rpf" --out-root "story_cutscenes" --limit 1000
```

---

## Upstream Credits

- [Sweet-Victory/protagonist-swap-mod](https://github.com/Sweet-Victory/protagonist-swap-mod): F5 swap menu and integrated Vicki voice
- [Sweet-Victory/vicki-mod](https://github.com/Sweet-Victory/vicki-mod): standalone VVPK loader
- [Apolinario/vicki-love](https://git.gtahub.st/Apolinario/vicki-love): `dialogue.bin` / `vicki-pack` tooling
- [JoJohanse/mandy-total-replace](https://github.com/JoJohanse/mandy-total-replace): RVC `mandy6` model and 17 converted cutscene stems

---

*Compiled by PREDATOR • Built in collaboration with Google AI • Modding pipeline for VODKA v0.9.2 • This repository contains code and documentation only (no copyrighted game assets)*

