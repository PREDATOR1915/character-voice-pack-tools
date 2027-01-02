# Character Voice Pack & Voice Studio Tools (GTA VI PC Recomp)

**Created by PREDATOR** (built in collaboration with Google AI)

> **Release Status (Jan 2, 2027 — v1.1 Packs & Voice Studio v0.5 Beta):**
> * **Jason Voice Pack (`raul-voice.dll` v1.1 + `raul.pack`):** **40,867** story lines (100% of spoken master lines) + **5,906** combat/action SFX + **578** checked dual-character cutscenes.
> * **Lucia Voice Pack (`mandy-voice.dll` v1.1 + `mandy.pack`):** Upgraded with **Sweet Victory's 225-epoch Mandy RVC model** + 180-epoch base (**38,999** story lines — 100% of spoken master lines + **5,805** combat/action SFX + **603** checked dual-character cutscenes).
> * **Vicki v2 (`vicki-voice.dll` + `vicki.pack`):** Full 225-epoch RVC pack currently building across dual GPUs.
> * **Launcher & Protagonist Swap 4.0 Support:** Self-contained 1-file `.dll` (with multi-DLL IAT chaining + experimental **CNF DirectStorage** `DStorageGetFactory` / `IDStorageQueue` hooks) + `mods\voices\<id>.pack` (`VVPK` v1.0) + 1-click `Install_Voice_Mods.bat` supporting **VODKA**, **Larp More Better**, **Hustler** & **CNF**.
> * **Voice Studio (`v0.5 Beta`):** Full modder GUI toolkit (8 languages, deterministic master offset maps, Character Search GPU scanner + live RAM subtitle tracker, shared Blue/Pink cutscene timeline editor + WhisperX auto-marker & BS-RoFormer stem separator, and 1-click `.dll` / `.pack` builder).

Independent, non-destructive character voice packs and modding tools for **GTA VI Xbox 1.0.2.1 PC recompilation builds** (VODKA, Larp More Better, Hustler, Darner, CNF). Runs cleanly from `mods\` with **zero edits** to game executables or `.rpf` archives.

---

## Part I — For Players

### 1. Download Ready-to-Play Packs

**[Download Voice Packs on Gofile](https://gofile.io/d/r8uYLUF9)**

* **`Raul_Voice_Pack_v1.1.zip`:** Custom 48 kHz Raul voice for **Jason** (`40,867` story lines + `5,906` SFX + `578` cutscenes). Includes `raul-voice.dll`, `voices\raul.pack` (for Protagonist Swap 4.0), and `Install_Voice_Mods.bat`.
* **`Mandy_Voice_Pack_v1.1.zip`:** Unified 225e/180e Mandy voice for **Lucia** (`38,999` story lines + `5,805` SFX + `603` cutscenes). Includes `mandy-voice.dll`, `voices\mandy.pack` (for Protagonist Swap 4.0), and `Install_Voice_Mods.bat`.
* **`Vicki_v2_Voice_Pack.zip` *(Coming Next)*:** Full 225-epoch Vicki voice pack for **Lucia** (`vicki-voice.dll` + `voices\vicki.pack`).

### 2. Install (`mods\`)

1. **1-Click Installer:** Extract the `.zip` into your game folder and run **`Install_Voice_Mods.bat`** (or drag and drop your game folder onto `Install_Voice_Mods.bat`). It automatically detects **VODKA**, **Larp More Better**, **Hustler**, and **CNF** (`cnf.exe`), installs the `.dll` into `mods\` and `.pack` into `mods\voices\`, and enables mods in Hustler's `START.cmd`.
2. **Manual Install:** Copy `<character>-voice.dll` into `mods\` (and optionally `<character>.pack` into `mods\voices\` for [Protagonist Swap 4.0](https://github.com/Sweet-Victory/protagonist-swap-mod)).
   * You can run **one Jason voice pack** (`raul-voice.dll`) and **one Lucia voice pack** (`mandy-voice.dll` or `vicki-voice.dll`) together in `mods\` at the same time—multi-DLL IAT chaining handles both cleanly.
   * If you use **Mandy** alongside Sweet Victory's Protagonist Swap mod, set **Vicki voice = Off** in its in-game menu (`Page Up` / `F5`) so the two Lucia hooks do not overlap.
3. **Uninstall:** Move `<character>-voice.dll` and `mods\voices\<character>.pack` out of `mods\`. Base game archives are never touched.

### 3. Launcher Compatibility

* **VODKA (`vodka.exe`), Larp More Better (`*larp-image*.exe`) & Hustler (`hustler.exe` / `darner.exe`):** Fully supported via `NtReadFile` / `ReadFile` IAT chaining and auto-archive detection (no manual `.ini` path edits required).
* **CNF (`cnf.exe`) *(Experimental)*:** `unified_base.dll` includes live COM vtable hooks for `DStorageGetFactory`, `IDStorageFactory` (`CreateQueue` / `OpenFile`), and `IDStorageQueue` (`EnqueueRequest` / `Submit`). Feedback from CNF testers is welcome.

---

## Part II — For Modders (Voice Studio `v0.5 Beta`)

All scripts, C++ DirectStorage/IAT hook source (`unified_voice_hook.cpp`), deterministic offset maps, and the **Voice Studio** GUI live in [`For Modders (Replicate for Any Character)/`](For%20Modders%20%28Replicate%20for%20Any%20Character%29).

### Key Features in Voice Studio `v0.5 Beta`

* **Deterministic Master Offset Maps (`47,239` Jason / `44,097` Lucia):** Subtitle-aligned `story000.rpf` + `audio.rpf` maps (`master_jason_offsets.json` / `master_lucia_offsets.json`) eliminate blind offset hunting when building new character packs.
* **Character Search & Live RAM Tracker (`hunt_character.py`):** GPU voice embedding scanner + live game RAM subtitle matcher + `[Y]` / `[N]` review queue with live-count tabs for mapping NPCs or rare open-world lines.
* **Shared Dual-Character Cutscene Pipeline:**
  * **Blue/Pink Timeline Editor:** Visual multi-speaker waveform editor (`Blue = Jason`, `Pink = Lucia`) saving reusable masks (`cutscene_masks/edits_0x<scene>.json`).
  * **Automated Speaker Marking (`auto_mark_whisperx.py`):** Word-level timestamps (`WhisperX` / `faster-whisper`) + `SpeechBrain ECAPA` speaker embeddings.
  * **Vocal Stem Separation & Remixing (`separate_and_remix_cutscenes.py`):** Per-channel `BS-RoFormer` vocal isolation + cosine-crossfaded RMS-matched remixing into `MCUT` containers.
* **1-Click Unified `.dll` & Protagonist Swap 4.0 `.pack` Builder:**
  * Compiles standalone 1-file `<name>-voice.dll` binaries (zero external `.ini` or `.pack` required for standalone play).
  * Exports `VVPK` v1.0 `mods\voices\<id>.pack` files directly from any unified `.dll` via `export_v4_pack.py`.
  * Built-in binary health check, automatic backups, and **8-language UI**.

### Quick CLI Usage (Modders)

```bash
# Launch Voice Studio GUI
python "For Modders (Replicate for Any Character)/voice_studio_app.py"

# Export a Protagonist Swap 4.0 .pack from any unified voice .dll
python "For Modders (Replicate for Any Character)/export_v4_pack.py" --dll mods/raul-voice.dll --owner jason --out mods/voices/raul.pack

# Auto-mark dual-character cutscene speakers (WhisperX + SpeechBrain ECAPA)
python "For Modders (Replicate for Any Character)/auto_mark_whisperx.py"

## Coming Next

* **Vicki v2 (`vicki-voice.dll` + `vicki.pack`):** Publish 225-epoch full pack to Gofile upon dual-GPU build completion.
* **Dual-Character Cutscenes:** Batch auto-mark and BS-RoFormer remix remaining scenes (`10 / 737` manually verified so far).
* **Combat & Movement Grunts:** Map remaining jump, hit, and damage grunt offsets in `story000.rpf`.
* **Clean `VoiceStudio\` Repository Layout:** Reorganize scripts, shared offset maps, and build tools into a clean modular folder tree for `v0.5 Beta`.

---

## Upstream Credits

* [Sweet-Victory/protagonist-swap-mod](https://github.com): Page Up / F5 swap menu, `VVPK` v1.0 `.pack` format, and 225-epoch Mandy & Vicki RVC models
* [Apolinario/vicki-love](https://gtahub.st): `dialogue.bin` / `vicki-pack` tooling
* [JoJohanse/mandy-total-replace](https://github.com): RVC `mandy6` model and early cutscene stems

---

*Compiled by PREDATOR • Built in collaboration with Google AI • Modding pipeline for GTA VI Xbox 1.0.2.1 PC builds • This repository contains code and documentation only (no copyrighted game assets).*
