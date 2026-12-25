#!/usr/bin/env python3
"""
Character Voice Pack Builder (VVPK Format) for VODKA v0.9.2
Created by PREDATOR
Converts RVC-generated .opus dialogue lines into a drop-in VVPK .pack mod
without modifying vodka.exe or rebuilding 20 GB base game .rpf archives.
"""
import argparse, shutil, struct, subprocess, tempfile, zlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

def parse_ogg_packets(ogg_bytes):
    pos, pkts, cur = 0, [], bytearray()
    while pos + 27 <= len(ogg_bytes):
        if ogg_bytes[pos:pos+4] != b"OggS":
            break
        nseg = ogg_bytes[pos+26]
        segs = ogg_bytes[pos+27:pos+27+nseg]
        body = pos + 27 + nseg
        for s in segs:
            cur.extend(ogg_bytes[body:body+s])
            body += s
            if s < 255:
                if cur and not cur.startswith((b"OpusHead", b"OpusTags")):
                    pkts.append(bytes(cur))
                cur.clear()
        pos = body
    return pkts

def parse_awc_packets(blk):
    pkts = []
    for block in range(0, len(blk), 2048):
        o, end = block, min(block + 2048, len(blk))
        while o + 2 <= end:
            n = struct.unpack_from("<H", blk, o)[0]
            if n == 0 or o + 2 + n > end:
                break
            pkts.append(blk[o+2:o+2+n])
            o += 2 + n
    return pkts

def pack_awc_blocks(pkts, target_size):
    out = bytearray(target_size)
    blk_idx, o = 0, 0
    for p in pkts:
        entry = struct.pack("<H", len(p)) + p
        if o + len(entry) > 2048:
            blk_idx += 1
            o = 0
        pos = blk_idx * 2048 + o
        if pos + len(entry) > target_size:
            return None
        out[pos:pos+len(entry)] = entry
        o += len(entry)
    return bytes(out)

def encode_to_fit(src_opus, target_size, tmp_dir, idx):
    pkts = parse_ogg_packets(src_opus.read_bytes())
    packed = pack_awc_blocks(pkts, target_size)
    if packed is not None:
        return packed
    for br in ("48k", "32k", "24k", "16k"):
        tmp_ogg = tmp_dir / f"{idx}_{br}.ogg"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(src_opus), "-ac", "1", "-ar", "48000",
             "-c:a", "libopus", "-b:a", br, "-frame_duration", "20", str(tmp_ogg)],
            check=True
        )
        pkts = parse_ogg_packets(tmp_ogg.read_bytes())
        packed = pack_awc_blocks(pkts, target_size)
        if packed is not None:
            return packed
    while pkts:
        pkts.pop()
        packed = pack_awc_blocks(pkts, target_size)
        if packed is not None:
            return packed
    return bytes(target_size)

def main():
    ap = argparse.ArgumentParser(description="Build a drop-in VVPK voice pack for VODKA v0.9.2")
    ap.add_argument("--name", default="mandy", help="Character prefix (e.g. mandy -> mandy-voice.*)")
    ap.add_argument("--originals", required=True, type=Path, help="Folder of original extracted .opus streams")
    ap.add_argument("--voices", required=True, type=Path, help="Folder of RVC-converted .opus voice lines")
    ap.add_argument("--template-dir", required=True, type=Path, help="Folder containing base vicki-voice.dll/.ini/.pack")
    ap.add_argument("--rpf", required=True, type=Path, help="Path to Game/pack/story000/story000.rpf")
    ap.add_argument("--out", required=True, type=Path, help="Output folder (e.g. VODKA/mods)")
    args = ap.parse_args()

    prefix = f"{args.name.lower()}-voice"
    sig_to_voice = {}
    for p in args.originals.glob("*.opus"):
        vf = args.voices / p.name
        if vf.is_file():
            pkts = parse_ogg_packets(p.read_bytes())
            if pkts:
                sig_to_voice[(len(pkts), pkts[0], pkts[-1])] = vf
    print(f"Indexed {len(sig_to_voice)} unique stream signatures.")

    pack_data = bytearray((args.template_dir / "vicki-voice.pack").read_bytes())
    blob_base = 0x6a6000
    jobs = []
    with open(args.rpf, "rb") as rpf:
        for idx, off in enumerate(range(0x480, 0xe30f0, 24)):
            rpf_off, rpf_sz, crc, t4_idx, blob_div16 = struct.unpack_from("<QIIII", pack_data, off)
            if rpf_sz == 0 or (rpf_sz % 2048) != 0:
                continue
            blob_off = blob_div16 * 16
            if blob_base + blob_off + rpf_sz > len(pack_data):
                continue
            rpf.seek(rpf_off)
            pkts = parse_awc_packets(rpf.read(rpf_sz))
            if pkts and (len(pkts), pkts[0], pkts[-1]) in sig_to_voice:
                jobs.append((idx, blob_base + blob_off, rpf_sz, sig_to_voice[(len(pkts), pkts[0], pkts[-1])]))
    print(f"Matched {len(jobs)} / 38703 voice blocks.")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        with ThreadPoolExecutor(max_workers=16) as ex:
            futs = {ex.submit(encode_to_fit, mfile, sz, tmp_path, idx): (boff, sz) for idx, boff, sz, mfile in jobs}
            for done, fut in enumerate(as_completed(futs), 1):
                boff, sz = futs[fut]
                pack_data[boff:boff+sz] = fut.result()
                if done % 3000 == 0 or done == len(jobs):
                    print(f"Packed {done}/{len(jobs)} blocks...")

    tbl_crc = zlib.crc32(pack_data[128:0x6a6000])
    blb_crc = zlib.crc32(pack_data[0x6a6000:0x2a857000])
    struct.pack_into("<II", pack_data, 116, tbl_crc, blb_crc)
    hdr_crc = zlib.crc32(pack_data[:124])
    struct.pack_into("<I", pack_data, 124, hdr_crc)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"{prefix}.pack").write_bytes(pack_data)

    dll_bytes = bytearray((args.template_dir / "vicki-voice.dll").read_bytes())
    if len(prefix) == 11:
        dll_bytes = dll_bytes.replace(b"vicki-voice", prefix.encode("ascii"))
    (args.out / f"{prefix}.dll").write_bytes(dll_bytes)

    ini_text = (args.template_dir / "vicki-voice.ini").read_text(encoding="utf-8", errors="ignore")
    if len(prefix) == 11:
        ini_text = ini_text.replace("vicki-voice", prefix)
    (args.out / f"{prefix}.ini").write_text(ini_text, encoding="utf-8")
    print(f"DONE! Built {prefix}.dll, {prefix}.ini, and {prefix}.pack in {args.out}")

if __name__ == "__main__":
    main()
