Character Voice Pack & Converter Tools (VODKA v0.9.2)

Created by PREDATOR (built in collaboration with Google AI)
Independent drop-in character voice packs and conversion tools for VODKA v0.9.2—running 100% from mods\ with zero edits to vodka.exe or Game\pack\story000\story000.rpf.
• Mandy Voice Pack (Independent — Gameplay + Cutscenes): Completely standalone and lives 100% inside mods\ (mandy-voice.* + mandy-cutscenes.*). Works with or without Protagonist Swap.
• Vicki Voice Pack (Sweet-Victory): Integrated directly into Sweet-Victory's Protagonist Swap mod (F5), with a standalone gameplay-only .pack (2-Vicki-Voice-Player-Ready.zip) also provided below.

Part I — For Players


1. Download Ready-to-Play Packs

• Download Both Voice Packs — Gofile Folder
	• 1-Mandy-Voice-Player-Ready.zip (570 MB) — Complete, independent drop-in Mandy voice pack (38,515 gameplay lines + 17 story cutscenes / 51 converted stems) — includes mandy-voice.dll, mandy-voice.ini, mandy-voice.pack, mandy-cutscenes.dll, and mandy-cutscenes.pack.
	• 2-Vicki-Voice-Player-Ready.zip (638 MB) — Standalone gameplay-only Vicki voice pack (vicki-voice.dll, vicki-voice.ini, vicki-voice.pack) extracted from Sweet-Victory's Vicki release.

2. Install (mods\)

1. Extract all mod files (mandy-voice.dll, mandy-voice.ini, mandy-voice.pack, mandy-cutscenes.dll, mandy-cutscenes.pack — or the vicki-voice.* files) directly into your mods\ folder next to vodka.exe. (Keep only one gameplay voice .dll in mods\ at a time.)
2. Launch the game. Protagonist Swap is optional—Mandy runs completely independently from mods\. (If you also have Sweet-Victory's F5 Protagonist Swap mod installed, keep Vicki voice = Off in the F5 menu so its built-in Vicki hook does not collide with Mandy.)
3. Revert anytime: Move mandy-voice.dll and mandy-cutscenes.dll out of mods\ to restore Lucia's original voice—base game files are never modified.
Note: Both voice packs replace Lucia's dialogue lines only (Jason keeps his original voice).

3. Clancy Launcher Users

Both .ini files default to relative paths (..\Game\...). If you use Clancy Launcher, open mandy-voice.ini (or vicki-voice.ini) and set the bottom two lines to your actual game folder:
ini
archive=C:\Path\To\Your\Game\pack\story000\story000.rpf
audio_archive=C:\Path\To\Your\Game\audio.rpf
Use o código com cuidado.

Part II — For Modders

All scripts, runtime loader templates, and base .ini configs live inside Modder-Files-Only/:

1. Gameplay Voice Pack Builder (lines_voice_tool.py)

Builds a drop-in VVPK .pack for the 38,515 single-character gameplay voice blocks without modifying vodka.exe or story000.rpf:
bash
python Modder-Files-Only/lines_voice_tool.py --name mandy --originals path/to/originals --voices path/to/new_voices --template-dir path/to/base_vicki --rpf "Game/pack/story000/story000.rpf" --out "VODKA/mods"
Use o código com cuidado.
• --name Length: Must be strictly 5 characters (e.g., mandy) so <5-chars>-voice (11 chars) matches vicki-voice for binary .dll patching.
• .ini Template: Automatically copies Modder-Files-Only/vicki-voice.ini and updates the pack= entry.

2. Cutscene Dialogue Extractor & MCUT Pack Builder (cutscene_audio_tool.py)

Extracts multi-stem RAGE ADAT cutscene containers (flags=0xFF21 and flags=0xFF25 across +0xC0..+0x340 page layouts) and builds non-destructive MCUT .pack cutscene add-ons (mandy-cutscenes.dll + mandy-cutscenes.pack) loaded in-memory from mods\:
bash
# Build a non-destructive MCUT .pack for mods/ from converted cutscene .opus stems
python Modder-Files-Only/cutscene_audio_tool.py build-cutscene-pack --audio-rpf "Game/pack/story000/story000.rpf" --mandy-cutscenes-dir "path/to/story000.cutscenes.rpf" --out-pack "VODKA/mods/mandy-cutscenes.pack"

# Or extract & repack custom multi-stem WAVs
python Modder-Files-Only/cutscene_audio_tool.py scan --audio-rpf "Game/pack/story000/story000.rpf"
python Modder-Files-Only/cutscene_audio_tool.py batch-extract --audio-rpf "Game/pack/story000/story000.rpf" --out-root "story_cutscenes" --limit 1000
Use o código com cuidado.
Upstream Credits: Built upon Sweet-Victory/protagonist-swap-mod (F5 swap menu & integrated Vicki voice), Sweet-Victory/vicki-mod (standalone VVPK loader), Apolinario/vicki-love (dialogue.bin / vicki-pack tooling), and JoJohanse/mandy-total-replace (RVC mandy6 model & converted cutscene stems).
Compiled by PREDATOR • Built in collaboration with Google AI • Modding pipeline for VODKA v0.9.2 • Code & documentation only (no copyrighted game assets included)
