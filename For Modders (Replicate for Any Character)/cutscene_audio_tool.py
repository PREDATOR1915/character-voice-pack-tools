#!/usr/bin/env python3
"""
Cutscene Audio Extractor & Repacker for GTA VI Recomp (VODKA v0.9.2 / VVPK)
Supports flags=0xFF21 (stream banks) and all flags=0xFF25 (multi-stem Opus cutscenes: +0x150 and +0x220).
"""
import argparse
import json
import struct
import subprocess
import tempfile
from pathlib import Path

def make_ogg_page(packets, granule_pos, serial=1, page_seq=0, header_type=0):
    seg_table = bytearray()
    body = bytearray()
    for p in packets:
        rem = len(p)
        while rem >= 255:
            seg_table.append(255)
            rem -= 255
        seg_table.append(rem)
        body.extend(p)
    hdr = struct.pack("<4sBBqIIIB", b"OggS", 0, header_type, granule_pos, serial, page_seq, 0, len(seg_table))
    page = bytearray(hdr) + seg_table + body
    crc = 0
    for b in page:
        crc ^= (b << 24)
        for _ in range(8):
            crc = ((crc << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if (crc & 0x80000000) else (crc << 1) & 0xFFFFFFFF
    struct.pack_into("<I", page, 22, crc)
    return bytes(page)

def opus_packets_to_ogg(pkts, out_ogg: Path):
    opus_head = struct.pack("<8sBBHLhB", b"OpusHead", 1, 1, 0, 48000, 0, 0)
    opus_tags = struct.pack("<8sI8sI", b"OpusTags", 8, b"PREDATOR", 0)
    out = bytearray()
    out.extend(make_ogg_page([opus_head], 0, page_seq=0, header_type=2))
    out.extend(make_ogg_page([opus_tags], 0, page_seq=1, header_type=0))
    granule = 0
    for i, pkt in enumerate(pkts):
        granule += 960
        htype = 4 if (i == len(pkts) - 1) else 0
        out.extend(make_ogg_page([pkt], granule, page_seq=i + 2, header_type=htype))
    out_ogg.write_bytes(out)

def parse_ogg_packets(ogg_bytes: bytes):
    pos, pkts, cur = 0, [], bytearray()
    while pos + 27 <= len(ogg_bytes):
        if ogg_bytes[pos:pos + 4] != b"OggS":
            break
        nseg = ogg_bytes[pos + 26]
        segs = ogg_bytes[pos + 27:pos + 27 + nseg]
        body = pos + 27 + nseg
        for s in segs:
            cur.extend(ogg_bytes[body:body + s])
            body += s
            if s < 255:
                if cur and not cur.startswith((b"OpusHead", b"OpusTags")):
                    pkts.append(bytes(cur))
                cur.clear()
        pos = body
    return pkts

def find_stream_headers_ff21(adat_buf: bytes):
    streams = []
    pos = 0
    while True:
        idx = adat_buf.find(b"\x0b\x01", pos)
        if idx == -1 or idx < 28:
            break
        sr_field = struct.unpack_from("<I", adat_buf, idx - 20)[0]
        if ((sr_field >> 16) == 0xBB80 or (sr_field & 0xFFFF) == 0xBB80):
            byte_len = struct.unpack_from("<I", adat_buf, idx - 28)[0]
            pkt_start = None
            for scan in range(idx + 4, min(idx + 32768, len(adat_buf) - 4), 2):
                plen = struct.unpack_from("<H", adat_buf, scan)[0]
                if 20 <= plen <= 1500 and (adat_buf[scan + 2] & 0xF8) in (0x78, 0x70, 0x68, 0x60, 0x58, 0xF8):
                    pkt_start = scan
                    break
            if pkt_start and byte_len > 0:
                streams.append({
                    "hdr_offset": idx - 28,
                    "byte_len": byte_len,
                    "pkt_start": pkt_start,
                    "pkt_end": min(idx - 28 + byte_len, len(adat_buf)),
                })
        pos = idx + 2
    return streams

def extract_opus_from_region(region: bytes):
    pkts = []
    o = 0
    while o + 2 <= len(region):
        n = struct.unpack_from("<H", region, o)[0]
        if n == 0:
            next_blk = ((o // 2048) + 1) * 2048
            if next_blk + 3 <= len(region) and (region[next_blk + 2] & 0xF8) in (0x78, 0x70, 0x68, 0x60, 0x58, 0xF8):
                o = next_blk
                continue
            break
        if n > 1500 or o + 2 + n > len(region):
            break
        pkts.append(region[o + 2:o + 2 + n])
        o += 2 + n
    return pkts

def pack_opus_to_region(pkts, target_len: int):
    out = bytearray(target_len)
    o = 0
    for p in pkts:
        entry = struct.pack("<H", len(p)) + p
        if o + len(entry) > target_len:
            return None
        out[o:o + len(entry)] = entry
        o += len(entry)
    return bytes(out)

def find_ff25_pkt_off(adat_buf: bytes) -> int:
    for pg in (0x800, 0x1000, 0x1800):
        if pg + 0x400 <= len(adat_buf):
            for off in range(0xC0, 0x380, 0x10):
                if adat_buf[pg+off:pg+off+2] == b"\xa0\x00" and off + 164 <= 0x800:
                    if adat_buf[pg+off+162:pg+off+164] == b"\xa0\x00":
                        return off
    return 0x150

def detect_ff25_layout(adat_buf: bytes, total_streams: int):
    pkt_off = find_ff25_pkt_off(adat_buf)
    opus_idx = adat_buf.find(b"\x0b\x01\x00\x00")
    if opus_idx != -1 and opus_idx >= 24:
        num_chunks, stride, num_audio = struct.unpack_from("<III", adat_buf, opus_idx - 24)
        if 1 <= num_audio <= 16 and stride >= 0x10000 and num_chunks >= 1:
            sub_stride = max(0x800, ((stride // num_audio) // 0x800) * 0x800)
            return num_chunks, stride, num_audio, sub_stride, pkt_off
    num_audio = max(1, total_streams - 1)
    stride = 0x80000
    sub_stride = max(0x800, ((stride // num_audio) // 0x800) * 0x800)
    num_chunks = max(1, (len(adat_buf) - 0x800 + stride - 1) // stride)
    return num_chunks, stride, num_audio, sub_stride, pkt_off
    num_audio = max(1, total_streams - 1)
    stride = 0x80000
    sub_stride = max(0x800, ((stride // num_audio) // 0x800) * 0x800)
    num_chunks = max(1, (len(adat_buf) - 0x800 + stride - 1) // stride)
    pkt_off = 0x220 if (len(adat_buf) > 0xA22 and adat_buf[0xA20:0xA22] == b"\xa0\x00") else 0x150
    return num_chunks, stride, num_audio, sub_stride, pkt_off

def cmd_scan(args):
    sz = args.audio_rpf.stat().st_size
    print(f"Scanning {args.audio_rpf} ({sz:,} bytes) for Opus ADAT containers...")
    hits = []
    with args.audio_rpf.open("rb") as f:
        chunk_size = 16 * 1024 * 1024
        for base in range(0, sz, chunk_size):
            f.seek(base)
            buf = f.read(chunk_size)
            for rel in range(0, len(buf) - 16, 0x1000):
                if buf[rel:rel+4] == b"ADAT":
                    ver, flags, streams, hdr_sz = struct.unpack_from("<HHII", buf, rel + 4)
                    if flags in (0xFF21, 0xFF25) and (b"\x0b\x01" in buf[rel:rel+2048]):
                        hits.append((base + rel, flags, streams, hdr_sz))
    for i, (off, flags, streams, hdr_sz) in enumerate(hits[:args.limit]):
        est_sz = (hits[i + 1][0] - off) if (i + 1 < len(hits)) else 0
        sz_str = f"size<=0x{est_sz:X} ({est_sz/1048576:.2f} MB)" if est_sz and est_sz < 0x4000000 else "size=end"
        print(f"  0x{off:09X} | flags=0x{flags:04X} | streams={streams:<3} | hdr_size=0x{hdr_sz:X} | {sz_str}")
    print(f"Total Opus ADAT containers found: {len(hits)}")

def cmd_extract(args):
    off = int(args.offset, 16) if args.offset.startswith("0x") else int(args.offset)
    read_len = int(args.size, 16) if args.size.startswith("0x") else int(args.size)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    with args.audio_rpf.open("rb") as f:
        f.seek(off)
        adat_buf = f.read(read_len)

    if adat_buf[:4] != b"ADAT":
        raise SystemExit(f"[!] Offset 0x{off:X} does not start with ADAT magic.")

    ver, flags, total_streams, hdr_sz = struct.unpack_from("<HHII", adat_buf, 4)
    manifest = {"audio_rpf_offset": off, "container_size": read_len, "flags": flags, "streams": []}

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        if flags == 0xFF25:
            num_chunks, stride, num_audio, sub_stride, pkt_off = detect_ff25_layout(adat_buf, total_streams)
            manifest["ff25"] = {
                "chunks": num_chunks, "stride": stride, "num_audio": num_audio,
                "sub_stride": sub_stride, "pkt_off": pkt_off
            }
            print(f"Extracting FF25 multi-stem ADAT @ 0x{off:X} ({num_audio} stems, {num_chunks} chunks, page+0x{pkt_off:X})")
            for s in range(num_audio):
                pkts = []
                for c in range(num_chunks):
                    s_start = 0x800 + c * stride + s * sub_stride
                    s_end = min(s_start + sub_stride, len(adat_buf))
                    for page_off in range(s_start, s_end, 0x800):
                        o = page_off + pkt_off
                        while o + 2 <= min(page_off + 0x800, len(adat_buf)):
                            n = struct.unpack_from("<H", adat_buf, o)[0]
                            if n == 0 or n > 1500 or o + 2 + n > len(adat_buf):
                                break
                            pkts.append(adat_buf[o + 2:o + 2 + n])
                            o += 2 + n
                wav_name = f"stem_{s:02d}.wav"
                wav_path = args.out_dir / wav_name
                if pkts:
                    ogg_path = tmp_dir / f"stem_{s:02d}.ogg"
                    opus_packets_to_ogg(pkts, ogg_path)
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ogg_path), str(wav_path)], check=False)
                    print(f"  [{s:02d}] {wav_name} ({len(pkts)*0.02:.2f}s, {len(pkts)} pkts)")
                manifest["streams"].append({"index": s, "wav": wav_name, "pkt_count": len(pkts)})
        else:
            streams = find_stream_headers_ff21(adat_buf)
            print(f"Extracting FF21 ADAT @ 0x{off:X} ({len(streams)} Opus stream(s))")
            for idx, st in enumerate(streams):
                region = adat_buf[st["pkt_start"]:st["pkt_end"]]
                pkts = extract_opus_from_region(region)
                wav_name = f"stream_{idx:02d}.wav"
                wav_path = args.out_dir / wav_name
                if pkts:
                    ogg_path = tmp_dir / f"stream_{idx:02d}.ogg"
                    opus_packets_to_ogg(pkts, ogg_path)
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ogg_path), str(wav_path)], check=False)
                    print(f"  [{idx:02d}] {wav_name} ({len(pkts)*0.02:.2f}s, {len(pkts)} pkts)")
                manifest["streams"].append({
                    "index": idx, "wav": wav_name,
                    "pkt_start": st["pkt_start"], "pkt_end": st["pkt_end"], "pkt_count": len(pkts),
                })

    (args.out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Saved manifest and WAV stems to {args.out_dir}")

def cmd_repack(args):
    manifest = json.loads((args.work_dir / "manifest.json").read_text(encoding="utf-8"))
    off = manifest["audio_rpf_offset"]
    read_len = manifest["container_size"]

    with args.audio_rpf.open("rb") as f:
        f.seek(off)
        adat_buf = bytearray(f.read(read_len))

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        if manifest.get("flags") == 0xFF25:
            info = manifest["ff25"]
            num_chunks, stride, sub_stride = info["chunks"], info["stride"], info["sub_stride"]
            pkt_off = info.get("pkt_off", 0x150)
            for st in manifest["streams"]:
                wav_path = args.work_dir / st["wav"]
                if not wav_path.exists():
                    continue
                s = st["index"]
                tmp_ogg = tmp_dir / f"repack_{s}.ogg"
                subprocess.run(
                    ["ffmpeg", "-v", "error", "-y", "-i", str(wav_path), "-ac", "1", "-ar", "48000",
                     "-c:a", "libopus", "-b:a", "64k", "-vbr", "off", "-frame_duration", "20", str(tmp_ogg)],
                    check=True
                )
                pkts = parse_ogg_packets(tmp_ogg.read_bytes())
                pkt_idx = 0
                for c in range(num_chunks):
                    s_start = 0x800 + c * stride + s * sub_stride
                    s_end = min(s_start + sub_stride, len(adat_buf))
                    for page_off in range(s_start, s_end, 0x800):
                        o = page_off + pkt_off
                        while o + 2 <= min(page_off + 0x800, len(adat_buf)):
                            n = struct.unpack_from("<H", adat_buf, o)[0]
                            if n == 0 or n > 1500 or o + 2 + n > len(adat_buf):
                                break
                            if pkt_idx < len(pkts):
                                p = pkts[pkt_idx][:n].ljust(n, b"\x00")
                                adat_buf[o + 2:o + 2 + n] = p
                                pkt_idx += 1
                            o += 2 + n
                print(f"  Repacked FF25 stem {wav_path.name} ({pkt_idx} pkts)")
        else:
            for st in manifest["streams"]:
                wav_path = args.work_dir / st["wav"]
                if not wav_path.exists():
                    continue
                target_len = st["pkt_end"] - st["pkt_start"]
                packed = None
                for br in ("48k", "32k", "24k", "16k"):
                    tmp_ogg = tmp_dir / f"repack_{st['index']}_{br}.ogg"
                    subprocess.run(
                        ["ffmpeg", "-v", "error", "-y", "-i", str(wav_path), "-ac", "1", "-ar", "48000",
                         "-c:a", "libopus", "-b:a", br, "-frame_duration", "20", str(tmp_ogg)],
                        check=True
                    )
                    pkts = parse_ogg_packets(tmp_ogg.read_bytes())
                    packed = pack_opus_to_region(pkts, target_len)
                    if packed is not None:
                        break
                if packed is None:
                    raise SystemExit(f"[!] {wav_path.name} exceeds byte budget (0x{target_len:X}B) even at 16 kbps.")
                adat_buf[st["pkt_start"]:st["pkt_end"]] = packed
                print(f"  Repacked {wav_path.name} into 0x{st['pkt_start']:X}..0x{st['pkt_end']:X}")

    args.out_adat.write_bytes(adat_buf)
    print(f"Saved patched ADAT container to {args.out_adat}")

def cmd_apply_rpf(args):
    manifest = json.loads((args.work_dir / "manifest.json").read_text(encoding="utf-8"))
    off = manifest["audio_rpf_offset"]
    read_len = manifest["container_size"]
    patched = args.patched_adat.read_bytes()
    if len(patched) != read_len:
        raise SystemExit(f"[!] Size mismatch: patched={len(patched)} vs expected={read_len}")

    backup_path = args.work_dir / f"backup_0x{off:X}.bin"
    with args.audio_rpf.open("r+b") as f:
        f.seek(off)
        orig = f.read(read_len)
        if not backup_path.exists():
            backup_path.write_bytes(orig)
            print(f"Saved original backup to {backup_path}")
        f.seek(off)
        f.write(patched)
    print(f"Successfully applied patched ADAT ({read_len:,} bytes) to {args.audio_rpf} @ 0x{off:X}")

def cmd_restore_rpf(args):
    manifest = json.loads((args.work_dir / "manifest.json").read_text(encoding="utf-8"))
    off = manifest["audio_rpf_offset"]
    read_len = manifest["container_size"]
    backup_path = args.work_dir / f"backup_0x{off:X}.bin"
    if not backup_path.exists():
        raise SystemExit(f"[!] Backup not found: {backup_path}")
    orig = backup_path.read_bytes()
    with args.audio_rpf.open("r+b") as f:
        f.seek(off)
        f.write(orig)
    print(f"Restored original ADAT ({read_len:,} bytes) to {args.audio_rpf} @ 0x{off:X}")


def cmd_batch_extract(args):
    sz = args.audio_rpf.stat().st_size
    hits = []
    with args.audio_rpf.open("rb") as f:
        chunk_size = 16 * 1024 * 1024
        for base in range(0, sz, chunk_size):
            f.seek(base)
            buf = f.read(chunk_size)
            for rel in range(0, len(buf) - 16, 0x1000):
                if buf[rel:rel+4] == b"ADAT":
                    ver, flags, streams, hdr_sz = struct.unpack_from("<HHII", buf, rel + 4)
                    if flags in (0xFF21, 0xFF25) and (b"\x0b\x01" in buf[rel:rel+2048]):
                        hits.append((base + rel, flags, streams))
    ff25_hits = [(off, hits[i+1][0] - off) for i, (off, fl, st) in enumerate(hits[:-1]) if fl == 0xFF25 and (hits[i+1][0] - off) <= 0x4000000]
    print(f"Found {len(ff25_hits)} FF25 cutscenes. Extracting up to {args.limit}...")
    for off, csize in ff25_hits[:args.limit]:
        out_dir = args.out_root / f"0x{off:X}"
        if (out_dir / "manifest.json").exists():
            continue
        sub_args = argparse.Namespace(audio_rpf=args.audio_rpf, offset=hex(off), size=hex(csize), out_dir=out_dir)
        cmd_extract(sub_args)


def cmd_batch_repack(args):
    folders = sorted([d for d in args.out_root.iterdir() if d.is_dir() and (d / "manifest.json").exists()])
    print(f"Found {len(folders)} extracted cutscene folders in {args.out_root}...")
    for d in folders:
        patched_path = d / "patched.adat"
        rep_args = argparse.Namespace(audio_rpf=args.audio_rpf, work_dir=d, out_adat=patched_path)
        cmd_repack(rep_args)
        if args.apply:
            app_args = argparse.Namespace(audio_rpf=args.audio_rpf, work_dir=d, patched_adat=patched_path)
            cmd_apply_rpf(app_args)

def cmd_batch_restore(args):
    folders = sorted([d for d in args.out_root.iterdir() if d.is_dir() and (d / "manifest.json").exists()])
    for d in folders:
        if (d / f"backup_{d.name}.bin").exists():
            res_args = argparse.Namespace(audio_rpf=args.audio_rpf, work_dir=d)
            cmd_restore_rpf(res_args)


def cmd_patch_mandy_cutscenes(args):
    import re
    hash_map = {}
    for op in args.mandy_cutscenes_dir.rglob("*.opus"):
        parts = op.stem.split("_")
        if len(parts) >= 2:
            h_bytes = struct.pack("<I", int(parts[1], 16))
            hash_map[h_bytes] = op
    print(f"Loaded {len(hash_map)} pre-converted Mandy cutscene .opus files.")

    pat = re.compile(b"|".join(re.escape(k) for k in hash_map))
    sz = args.audio_rpf.stat().st_size
    matched_offs = set()
    with args.audio_rpf.open("rb") as f:
        chunk = 32 * 1024 * 1024
        for base in range(0x110000000, min(sz, 0x190000000), chunk):
            f.seek(base)
            buf = f.read(chunk)
            for m in pat.finditer(buf):
                idx = m.start()
                adat_idx = buf.rfind(b"ADAT", max(0, idx - 0x200), idx)
                if adat_idx != -1:
                    matched_offs.add(base + adat_idx)

    args.backup_dir.mkdir(parents=True, exist_ok=True)
    patched_streams = 0
    for off in sorted(matched_offs):
        with args.audio_rpf.open("rb") as f:
            f.seek(off)
            probe = f.read(0x2000000)
        next_adat = probe.find(b"ADAT", 0x1000)
        csize = next_adat if next_adat != -1 else len(probe)
        adat_buf = bytearray(probe[:csize])

        bak_file = args.backup_dir / f"0x{off:X}.bin"
        if not bak_file.exists():
            bak_file.write_bytes(adat_buf)

        ver, flags, total_streams, hdr_sz = struct.unpack_from("<HHII", adat_buf, 4)
        num_chunks, stride, num_audio, sub_stride, pkt_off = detect_ff25_layout(adat_buf, total_streams)

        # Map stream index s (0..num_audio-1) via stream header hash in 0x00..0x200
        hdr_slice = bytes(adat_buf[:0x200])
        stream_hashes = []
        pos = 0
        while True:
            idx = hdr_slice.find(b"\x80\xbb\x0b\x01", pos)
            if idx == -1:
                break
            if idx >= 10:
                h_bytes = hdr_slice[idx - 10:idx - 6]
                stream_hashes.append(h_bytes)
            pos = idx + 4

        replaced_in_this = 0
        if flags != 0xFF25:
            ff21_streams = find_stream_headers_ff21(adat_buf)
            for s, st in enumerate(ff21_streams):
                h_off = st["hdr_offset"] + 18
                h_bytes = bytes(adat_buf[h_off:h_off+4])
                if h_bytes not in hash_map:
                    continue
                op_file = hash_map[h_bytes]
                pkts = parse_ogg_packets(op_file.read_bytes())
                target_len = st["pkt_end"] - st["pkt_start"]
                packed = pack_opus_to_region(pkts, target_len)
                if packed is not None:
                    adat_buf[st["pkt_start"]:st["pkt_end"]] = packed
                    replaced_in_this += 1
                    patched_streams += 1
                    print(f"  [0x{off:X} FF21] stem_{s:02d} <- {op_file.parent.name}/{op_file.name} ({len(pkts)} pkts)")
        else:
            for s, h_bytes in enumerate(stream_hashes[:num_audio]):
                if h_bytes not in hash_map:
                    continue
                op_file = hash_map[h_bytes]
                pkts = parse_ogg_packets(op_file.read_bytes())
                pkt_idx = 0
                for c in range(num_chunks):
                    s_start = 0x800 + c * stride + s * sub_stride
                    s_end = min(s_start + sub_stride, len(adat_buf))
                    for page_off in range(s_start, s_end, 0x800):
                        o = page_off + pkt_off
                        while o + 2 <= min(page_off + 0x800, len(adat_buf)):
                            n = struct.unpack_from("<H", adat_buf, o)[0]
                            if n == 0 or n > 1500 or o + 2 + n > len(adat_buf):
                                break
                            if pkt_idx < len(pkts):
                                p = pkts[pkt_idx][:n].ljust(n, b"\x00")
                                adat_buf[o + 2:o + 2 + n] = p
                                pkt_idx += 1
                            o += 2 + n
                replaced_in_this += 1
                patched_streams += 1
                print(f"  [0x{off:X} FF25] stem_{s:02d} <- {op_file.parent.name}/{op_file.name} ({pkt_idx} pkts)")

        if replaced_in_this > 0:
            with args.audio_rpf.open("r+b") as f:
                f.seek(off)
                f.write(adat_buf)

    print(f"DONE! Patched {patched_streams} Mandy cutscene stems across {len(matched_offs)} containers into {args.audio_rpf}")
    print(f"Original backups saved in {args.backup_dir}")

def cmd_restore_mandy_cutscenes(args):
    baks = sorted(args.backup_dir.glob("0x*.bin"))
    if not baks:
        raise SystemExit(f"[!] No backup .bin files found in {args.backup_dir}")
    with args.audio_rpf.open("r+b") as f:
        for b in baks:
            off = int(b.stem, 16)
            data = b.read_bytes()
            f.seek(off)
            f.write(data)
            print(f"Restored 0x{off:X} ({len(data):,} bytes)")
    print(f"Successfully restored all {len(baks)} original cutscene containers!")


def cmd_build_cutscene_pack(args):
    import re
    hash_map = {}
    for op in args.mandy_cutscenes_dir.rglob("*.opus"):
        parts = op.stem.split("_")
        if len(parts) >= 2:
            hash_map[struct.pack("<I", int(parts[1], 16))] = op
    print(f"Loaded {len(hash_map)} pre-converted cutscene .opus files.")

    pat = re.compile(b"|".join(re.escape(k) for k in hash_map))
    sz = args.audio_rpf.stat().st_size
    matched_offs = set()
    with args.audio_rpf.open("rb") as f:
        chunk = 32 * 1024 * 1024
        for base in range(0x110000000, min(sz, 0x190000000), chunk):
            f.seek(base)
            buf = f.read(chunk)
            for m in pat.finditer(buf):
                idx = m.start()
                adat_idx = buf.rfind(b"ADAT", max(0, idx - 0x200), idx)
                if adat_idx != -1:
                    matched_offs.add(base + adat_idx)

    entries = []
    for off in sorted(matched_offs):
        with args.audio_rpf.open("rb") as f:
            f.seek(off)
            probe = f.read(0x2000000)
        next_adat = probe.find(b"ADAT", 0x1000)
        csize = next_adat if next_adat != -1 else len(probe)
        adat_buf = bytearray(probe[:csize])
        ver, flags, total_streams, hdr_sz = struct.unpack_from("<HHII", adat_buf, 4)
        num_chunks, stride, num_audio, sub_stride, pkt_off = detect_ff25_layout(adat_buf, total_streams)

        hdr_slice = bytes(adat_buf[:0x200])
        stream_hashes = []
        pos = 0
        while True:
            idx = hdr_slice.find(b"\x80\xbb\x0b\x01", pos)
            if idx == -1:
                break
            if idx >= 10:
                stream_hashes.append(hdr_slice[idx - 10:idx - 6])
            pos = idx + 4

        replaced = 0
        for s, h_bytes in enumerate(stream_hashes[:num_audio]):
            if h_bytes not in hash_map:
                continue
            pkts = parse_ogg_packets(hash_map[h_bytes].read_bytes())
            pkt_idx = 0
            for c in range(num_chunks):
                s_start = 0x800 + c * stride + s * sub_stride
                s_end = min(s_start + sub_stride, len(adat_buf))
                for page_off in range(s_start, s_end, 0x800):
                    o = page_off + pkt_off
                    while o + 2 <= min(page_off + 0x800, len(adat_buf)):
                        n = struct.unpack_from("<H", adat_buf, o)[0]
                        if n == 0 or n > 1500 or o + 2 + n > len(adat_buf):
                            break
                        if pkt_idx < len(pkts):
                            p = pkts[pkt_idx][:n].ljust(n, b"\x00")
                            adat_buf[o + 2:o + 2 + n] = p
                            pkt_idx += 1
                        o += 2 + n
            replaced += 1
        if replaced > 0:
            entries.append((off, bytes(adat_buf)))

    hdr_len = 16 + len(entries) * 24
    out = bytearray(struct.pack("<4sIII", b"MCUT", 1, len(entries), 0))
    cur_off = hdr_len
    for rpf_off, blob in entries:
        out.extend(struct.pack("<QQQ", rpf_off, len(blob), cur_off))
        cur_off += len(blob)
    for _, blob in entries:
        out.extend(blob)
    args.out_pack.write_bytes(out)
    print(f"Built {args.out_pack} ({len(out):,} bytes, {len(entries)} cutscene containers)")

def main():
    ap = argparse.ArgumentParser(description="Extract and repack GTA VI Recomp cutscene ADAT audio")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_scan = sub.add_parser("scan", help="List Opus ADAT containers in RPF")
    p_scan.add_argument("--audio-rpf", required=True, type=Path)
    p_scan.add_argument("--limit", type=int, default=30)
    p_scan.set_defaults(func=cmd_scan)

    p_ext = sub.add_parser("extract", help="Extract ADAT streams to WAV")
    p_ext.add_argument("--audio-rpf", required=True, type=Path)
    p_ext.add_argument("--offset", required=True, help="Hex offset (e.g. 0x13B853000)")
    p_ext.add_argument("--size", required=True, help="Container byte size (e.g. 0x3E5000)")
    p_ext.add_argument("--out-dir", required=True, type=Path)
    p_ext.set_defaults(func=cmd_extract)

    p_rep = sub.add_parser("repack", help="Repack edited WAVs into ADAT")
    p_rep.add_argument("--audio-rpf", required=True, type=Path)
    p_rep.add_argument("--work-dir", required=True, type=Path)
    p_rep.add_argument("--out-adat", required=True, type=Path)
    p_rep.set_defaults(func=cmd_repack)

    p_app = sub.add_parser("apply-rpf", help="Write patched ADAT into RPF with automatic backup")
    p_app.add_argument("--audio-rpf", required=True, type=Path)
    p_app.add_argument("--work-dir", required=True, type=Path)
    p_app.add_argument("--patched-adat", required=True, type=Path)
    p_app.set_defaults(func=cmd_apply_rpf)

    p_res = sub.add_parser("restore-rpf", help="Restore original ADAT backup into RPF")
    p_res.add_argument("--audio-rpf", required=True, type=Path)
    p_res.add_argument("--work-dir", required=True, type=Path)
    p_res.set_defaults(func=cmd_restore_rpf)

    p_bext = sub.add_parser("batch-extract", help="Batch-extract FF25 cutscenes")
    p_bext.add_argument("--audio-rpf", required=True, type=Path)
    p_bext.add_argument("--out-root", required=True, type=Path)
    p_bext.add_argument("--limit", type=int, default=10)
    p_bext.set_defaults(func=cmd_batch_extract)

    p_brep = sub.add_parser("batch-repack", help="Repack (and optionally apply) all extracted cutscene folders")
    p_brep.add_argument("--audio-rpf", required=True, type=Path)
    p_brep.add_argument("--out-root", required=True, type=Path)
    p_brep.add_argument("--apply", action="store_true", help="Also write patched ADATs into RPF with automatic backup")
    p_brep.set_defaults(func=cmd_batch_repack)

    p_bres = sub.add_parser("batch-restore", help="Restore all backed-up cutscenes into RPF")
    p_bres.add_argument("--audio-rpf", required=True, type=Path)
    p_bres.add_argument("--out-root", required=True, type=Path)
    p_bres.set_defaults(func=cmd_batch_restore)

    p_pm = sub.add_parser("patch-mandy-cutscenes", help="Inject pre-converted Mandy cutscene .opus stems into story000.rpf")
    p_pm.add_argument("--audio-rpf", required=True, type=Path)
    p_pm.add_argument("--mandy-cutscenes-dir", required=True, type=Path)
    p_pm.add_argument("--backup-dir", default=Path("mandy_cutscenes_backup"), type=Path)
    p_pm.set_defaults(func=cmd_patch_mandy_cutscenes)

    p_rm = sub.add_parser("restore-mandy-cutscenes", help="Restore original cutscene containers from backup")
    p_rm.add_argument("--audio-rpf", required=True, type=Path)
    p_rm.add_argument("--backup-dir", default=Path("mandy_cutscenes_backup"), type=Path)
    p_rm.set_defaults(func=cmd_restore_mandy_cutscenes)

    p_bp = sub.add_parser("build-cutscene-pack", help="Build a non-destructive MCUT .pack for mods/ from converted cutscene stems")
    p_bp.add_argument("--audio-rpf", required=True, type=Path)
    p_bp.add_argument("--mandy-cutscenes-dir", required=True, type=Path)
    p_bp.add_argument("--out-pack", default=Path("mandy-cutscenes.pack"), type=Path)
    p_bp.set_defaults(func=cmd_build_cutscene_pack)

    args = ap.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
