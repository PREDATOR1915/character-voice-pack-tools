# Character Voice Pack & Voice Studio Tools (VODKA v0.9.2)

**Created by PREDATOR** (built in collaboration with Google AI)

> **Status Update (Jan 2, 2027 — Day 7):**
> * **Jason Voice Pack (`raul-voice.dll` v1.1):** Working in gameplay (**`40,867`** story lines — 100% of spoken master lines + `5,906` short combat/action lines, including phone calls) + checked dual-character cutscenes (`578` entries), plus **`raul.pack`** export support for **Protagonist Swap 4.0**.
> * **Lucia Voice Pack (`mandy-voice.dll` v1.1):** Upgraded with **Sweet Victory's 225-epoch Mandy RVC model** + 180-epoch base (**`38,999`** story lines — 100% of spoken master lines + `5,805` short gameplay lines) + checked dual-character cutscenes (`603` entries).
> * **Deterministic Master Offset Maps & Protagonist Swap 4.0 Compatibility:** Extracted deterministic subtitle-aligned offset maps (`47,239` Jason / `44,097` Lucia) and added `export_v4_pack.py` so unified `.dll` packs export directly to `mods\voices\<id>.pack` (`VVPK` v1.0). Multi-DLL IAT chaining + `Install_Voice_Mods.bat` support **VODKA**, **Larp More Better** & **Hustler** *(note: CNF uses DirectStorage and is unsupported)*.
> * **Cutscenes & Grunts:** Reviewing remaining dual-character cutscenes (`10 / 737` manually checked; exploring multi-channel `ch0`/`ch1` BS-RoFormer vocal separation + WhisperX speaker auto-marking) and mapping remaining jump/hit/damage grunt offsets in `story000.rpf`.
> * **Voice Studio (`v0.5 Beta`):** Internal GUI toolkit (8 languages, deterministic master offset maps, shared Blue/Pink cutscene timeline editor, AI transcription browser across `41,865` lines, **Character Search** GPU scanner + live RAM subtitle tracker + `[Y]`/`[N]` review queue with live-count tabs, and 1-click `.dll` / `.pack` build, health check & backup) — coming to this repository soon.


Independent drop-in character voice packs and conversion tools for VODKA v0.9.2, running from `mods\` with zero edits to `vodka.exe` or `Game\pack\story000\story000.rpf`.

- **Jason Voice Pack (`raul-voice.dll` ? WIP):** Custom 48 kHz Raul voice replacement for Jason (`36,130` story lines + `5,906` short gameplay lines).
- **Mandy Voice Pack (`mandy-voice.*`):** Standalone Lucia voice replacement (`38,515+` gameplay lines). Works with or without [Sweet-Victory's Protagonist Swap mod](https://github.comSweet-Victory/protagonist-swap-mod).
- **Vicki Voice Pack (`vicki-voice.*`):** Standalone gameplay-only Vicki voice replacement for Lucia (`2-Vicki-Voice-Player-Ready.zip`).

---

## Part I ? For Players

### 1. Download Ready-to-Play Packs

**[Download legacy release packs (Gofile folder)](https://gofile.io/d/r8uYLUF9)** *(Updated 1-file unified `raul-voice.dll` & `mandy-voice.dll` packs coming soon)*

- **`1-Mandy-Voice-Player-Ready.zip` (570 MB):** Mandy voice pack (`38,515` gameplay lines + early cutscene stems). Includes `mandy-voice.dll`, `mandy-voice.ini`, `mandy-voice.pack`, `mandy-cutscenes.dll`, `mandy-cutscenes.pack` and the PDF reference.
- **`2-Vicki-Voice-Player-Ready.zip` (638 MB):** Gameplay-only Vicki voice pack. Includes `vicki-voice.dll`, `vicki-voice.ini`, `vicki-voice.pack` and the PDF reference. Works combined with Sweet-Victory's Protagonist Swap mod or standalone.

### 2. Install (`mods\`)

1. Extract the mod files directly into the `mods\` folder next to `vodka.exe`.
   - You can combine **one Jason voice pack** (e.g. `raul-voice.dll`) and **one Lucia voice pack** (e.g. `mandy-voice.dll` or `vicki-voice.dll`) at the same time, as they target separate character offsets. Avoid placing two packs for the *same* protagonist in `mods\` together.
2. Launch the game. Protagonist Swap is optional. If you use Mandy with Sweet-Victory's Protagonist Swap mod installed, set **Vicki voice = Off** in its in-game menu (`Page Up` / `F5`) so its built-in Vicki hook does not collide with Mandy.
3. To revert, move the voice `.dll` / `.pack` files out of `mods\`. Base game files are never modified.

### 3. Alternate Launchers (Clancy Launcher, Darner Native & ReLove)

* **Clancy Launcher:** Legacy `.ini` files default to relative paths (`..\Game\...`). Open `mandy-voice.ini` (or `vicki-voice.ini`) and set the bottom two lines to your actual game folder:

      archive=C:\Path\To\Your\Game\pack\story000\story000.rpf
      audio_archive=C:\Path\To\Your\Game\audio.rpf

* **Darner Native (`darner.exe`) + ReLove:** Legacy `mandy-voice.dll` / `vicki-voice.dll` loaders hook `NtReadFile` in `vodka.exe`'s main IAT, which `darner.exe` does not import (`HOOK H2 FAIL import slot not found`).
  * If you play on **Darner Native**, either use the community fork [jackiee/mandylove](https://gtahub.st) (which wraps `mandy-voice.pack` + `mandy-cutscenes.pack` for Darner Native?remember to back up your saves first), **or** wait for the upcoming **1-file unified `.dll` release**, which auto-detects archives by filename and hooks across both VODKA and Darner Native out of the box.

---

## Part II ? For Modders

The scripts, cutscene loader and base `.ini` configs are in [`For Modders (Replicate for Any Character)/`](For%20Modders%20%28Replicate%20for%20Any%20Character%29).

### Voice Studio (`v0.5 Beta` ? Upcoming GUI Release)

Currently in active internal testing before being published here for mod authors:
- **Multi-Pack Character Start Screen:** Manage separate custom voice packs for **Jason** and **Lucia** with an inline pack creator.
- **1-Click Gameplay Pipeline:** Extract character dialogue streams from `story000.rpf` and `audio.rpf`, batch-convert via Applio RVC (single or dual-GPU), pack into a self-contained `.dll`, verify binary health, and install with automatic backups.
- **Built-in Voice Line Browser:** Waveform player with on-click and batch AI speech-to-text transcription (`faster-whisper`) to search spoken dialogue across `41,865+` gameplay lines.
- **Shared Cutscene Timeline Editor (Experimental):** Multi-speaker waveform editor (`Blue = Jason`, `Pink = Lucia`) designed so mapped speaker timestamps can be reused across future voice packs.

### 1. Gameplay Voice Pack Builder (`lines_voice_tool.py`)

Builds a drop-in VVPK `.pack` for single-character gameplay voice blocks without modifying `vodka.exe` or `story000.rpf`:

    python "For Modders (Replicate for Any Character)/lines_voice_tool.py" --name mandy --originals path/to/originals --voices path/to/new_voices --template-dir path/to/base_vicki --rpf "Game/pack/story000/story000.rpf" --out "VODKA/mods"

- **`--name` length:** must be exactly 5 characters (e.g. `mandy`, `rauls`), so `<name>-voice` (11 characters) matches `vicki-voice` for binary `.dll` patching.
- **Template files:** `--template-dir` must contain the base `vicki-voice.dll`, `.ini` and `.pack`. The new `.ini` is generated from that `vicki-voice.ini`.

### 2. Cutscene Dialogue Extractor & MCUT Pack Builder (`cutscene_audio_tool.py`)

Extracts multi-stem RAGE ADAT cutscene containers (`flags=0xFF21` and `flags=0xFF25` across `+0xC0..+0x340` page layouts) and builds non-destructive MCUT cutscene add-ons (`mandy-cutscenes.dll` + `mandy-cutscenes.pack`) loaded in memory from `mods\`:

    python "For Modders (Replicate for Any Character)/cutscene_audio_tool.py" build-cutscene-pack --audio-rpf "Game/pack/story000/story000.rpf" --mandy-cutscenes-dir "path/to/story000.cutscenes.rpf" --out-pack "VODKA/mods/mandy-cutscenes.pack"
    python "For Modders (Replicate for Any Character)/cutscene_audio_tool.py" scan --audio-rpf "Game/pack/story000/story000.rpf"
    python "For Modders (Replicate for Any Character)/cutscene_audio_tool.py" batch-extract --audio-rpf "Game/pack/story000/story000.rpf" --out-root "story_cutscenes" --limit 1000

---

## Upstream Credits

- [Sweet-Victory/protagonist-swap-mod](https://github.com/Sweet-Victory/protagonist-swap-mod): Page Up / F5 swap menu and integrated Vicki voice
- [Apolinario/vicki-love](https://git.gtahub.st/Apolinario/vicki-love): `dialogue.bin` / `vicki-pack` tooling
- [JoJohanse/mandy-total-replace](https://github.com/JoJohanse/mandy-total-replace): RVC `mandy6` model and early cutscene stems

---

*Compiled by PREDATOR ? Built in collaboration with Google AI ? Modding pipeline for VODKA v0.9.2 ? This repository contains code and documentation only (no copyrighted game assets)*
