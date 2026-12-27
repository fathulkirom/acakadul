#!/usr/bin/env python3
"""Local multilingual IPA CTC forced alignment for EP001 speech assets."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import time
import unicodedata
from pathlib import Path

import epitran
import numpy as np
import torch
from transformers import AutoModelForCTC

ROOT = Path(__file__).resolve().parents[3]
TIMELINE = ROOT / "production/EP001/TIMELINE.json"
MANIFEST = ROOT / "production/EP001/audio/cues/manifest.json"
PHONE_NORMALIZE = {"͡": "", "͜": ""}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def decode_16k(path):
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:1"],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return np.frombuffer(proc.stdout, dtype="<f4").copy()


def word_phone_groups(epi, word, vocab):
    phones = []
    for row in epi.word_to_tuples(word):
        if row[0] != "L":
            continue
        for phone in row[4]:
            original = unicodedata.normalize("NFC", phone[0])
            tokens = []
            normalized = original
            for ch in normalized:
                ch = PHONE_NORMALIZE.get(ch, ch)
                if not ch:
                    continue
                if ch not in vocab:
                    raise ValueError(f"unsupported IPA label {ch!r} in {word!r}")
                tokens.append(ch)
            if tokens:
                phones.append((original, tokens))
    if not phones:
        raise ValueError(f"No phone labels for {word!r}")
    return phones


def viseme_for(phone):
    phone = phone.lower()
    if phone in {"m", "b", "p"}:
        return "MBP"
    if phone in {"f", "v"}:
        return "FV"
    if phone in {"s", "z", "ʃ", "ʒ", "ɕ", "t͡ɕ", "d͡ʒ", "tɕ", "dʒ"}:
        return "SZ"
    if phone.startswith("a"):
        return "A"
    if phone.startswith("i"):
        return "I"
    if phone.startswith("u"):
        return "U"
    if phone.startswith("o"):
        return "O"
    if phone.startswith(("e", "ə")):
        return "E"
    return "REST"


def viterbi(log_probs, ids, blank):
    frames = log_probs.shape[0]
    ext = np.full(2 * len(ids) + 1, blank, dtype=np.int64)
    ext[1::2] = ids
    states = len(ext)
    neg = np.float32(-1e30)
    prev = np.full(states, neg, dtype=np.float32)
    prev[0] = log_probs[0, blank]
    prev[1] = log_probs[0, ext[1]]
    back = np.zeros((frames, states), dtype=np.uint8)
    allowed_skip = np.zeros(states, dtype=bool)
    for state in range(2, states):
        allowed_skip[state] = ext[state] != blank and ext[state] != ext[state - 2]
    for frame in range(1, frames):
        stay = prev
        advance = np.full(states, neg, dtype=np.float32)
        advance[1:] = prev[:-1]
        skip = np.full(states, neg, dtype=np.float32)
        skip[2:] = prev[:-2]
        candidates = np.stack((stay, advance, skip))
        candidates[2, ~allowed_skip] = neg
        choice = np.argmax(candidates, axis=0)
        prev = candidates[choice, np.arange(states)] + log_probs[frame, ext]
        back[frame] = choice
    state = states - 1 if prev[-1] >= prev[-2] else states - 2
    total = float(prev[state])
    path = np.empty(frames, dtype=np.int32)
    for frame in range(frames - 1, -1, -1):
        path[frame] = state
        if frame:
            state -= int(back[frame, state])
    return path, ext, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", help="comma-separated pilot cue ids; omit to align every primary cue")
    ap.add_argument("--shortest-alt-for", help="comma-separated cue ids; align shortest measured alternate instead of primary")
    ap.add_argument("--out", required=True, help="external JSON report path")
    args = ap.parse_args()
    model_dir = Path(os.environ["ACAKADUL_ALIGNMENT_MODEL"])
    timeline = json.loads(TIMELINE.read_text())
    manifest = json.loads(MANIFEST.read_text())
    alternate_manifest = json.loads((ROOT / "production/EP001/audio/alternate-takes/manifest.json").read_text())
    alternate_entries = {}
    for item in alternate_manifest["entries"]:
        alternate_entries.setdefault(item["cue_id"], []).append(item)
    entries = {x["cue_id"]: x for x in manifest["entries"]}
    speeches = {x["id"]: x for x in timeline["audio"]["speech"]}
    selected = set(args.ids.split(",")) if args.ids else set(speeches)
    alt_for = set(args.shortest_alt_for.split(",")) if args.shortest_alt_for else set()
    if alt_for - selected:
        raise ValueError("Every alternate-take cue must also be selected with --ids")
    unknown = selected - set(speeches)
    if unknown:
        raise ValueError(f"Unknown cue ids: {sorted(unknown)}")
    vocab = json.loads((model_dir / "vocab.json").read_text())
    blank = vocab.get("<pad>")
    if blank is None:
        raise ValueError("Pinned model vocabulary has no CTC blank token")
    epi = epitran.Epitran("ind-Latn")
    started = time.time()
    model = AutoModelForCTC.from_pretrained(str(model_dir), local_files_only=True, low_cpu_mem_usage=True).to("mps").eval()
    if str(next(model.parameters()).device) != "mps:0":
        raise RuntimeError("Expected explicit MPS device; refusing fallback")
    results = []
    for cue_id in sorted(selected, key=lambda x: int(x[2:])):
        speech = speeches[cue_id]
        cue = timeline["cues"][int(speech["cue_index"])]
        if not cue:
            raise ValueError(f"Timeline cue missing: {cue_id}")
        entry = entries[cue_id]
        take_kind = "primary"
        if cue_id in alt_for:
            candidates = alternate_entries.get(cue_id, [])
            if not candidates:
                raise ValueError(f"No measured alternate takes for {cue_id}")
            entry = min(candidates, key=lambda item: item["actual_sample_count"])
            take_kind = "shortest_alternate"
        audio_folder = "alternate-takes" if take_kind == "shortest_alternate" else "cues"
        audio_path = ROOT / "production/EP001/audio" / audio_folder / entry["file"]
        waveform = decode_16k(audio_path)
        with torch.inference_mode():
            logits = model(torch.from_numpy(waveform).unsqueeze(0).to("mps")).logits.float().cpu()[0].numpy()
        shifted = logits - logits.max(axis=1, keepdims=True)
        log_probs = shifted - np.log(np.exp(shifted).sum(axis=1, keepdims=True))
        token_ids, word_ranges = [], []
        for match in re.finditer(r"[^\W_]+(?:['’][^\W_]+)*", cue["content"], flags=re.UNICODE):
            word = match.group(0)
            phones = word_phone_groups(epi, word, vocab)
            start_idx = len(token_ids)
            phone_ranges = []
            for phone, chars in phones:
                phone_start = len(token_ids)
                token_ids.extend(vocab[p] for p in chars)
                phone_ranges.append((phone, phone_start, len(token_ids)))
            word_ranges.append((word, start_idx, len(token_ids), phone_ranges))
        if len(token_ids) + 1 > logits.shape[0]:
            raise ValueError(f"Not enough frames to align {cue_id}")
        path, ext, score = viterbi(log_probs, token_ids, blank)
        probabilities = np.exp(log_probs)
        labels = []
        audio_samples_48k = int(entry["actual_sample_count"])
        slot_start = int(speech["slot_start_sample"])
        frame_width_samples = audio_samples_48k / logits.shape[0]
        all_phones = []
        for word, first, stop, phone_ranges in word_ranges:
            states = np.arange(first * 2 + 1, stop * 2 + 1, 2)
            frame_ids = np.flatnonzero(np.isin(path, states))
            if len(frame_ids) == 0:
                raise ValueError(f"Unaligned word {word!r} in {cue_id}")
            first_frame, last_frame = int(frame_ids[0]), int(frame_ids[-1])
            start_sample = slot_start + round(first_frame * frame_width_samples)
            end_sample = slot_start + round((last_frame + 1) * frame_width_samples)
            confidence_values = []
            for idx in range(first, stop):
                token_frames = np.flatnonzero(path == idx * 2 + 1)
                if len(token_frames):
                    confidence_values.extend(probabilities[token_frames, token_ids[idx]].tolist())
            labels.append({
                "word": word, "start_sample": start_sample, "end_sample": end_sample,
                "start_uncertainty_samples": max(1, round(frame_width_samples / 2)),
                "end_uncertainty_samples": max(1, round(frame_width_samples / 2)),
                "mean_ctc_token_posterior": round(float(np.mean(confidence_values)), 5) if confidence_values else 0,
                "ipa": "".join(phone for phone, _, _ in phone_ranges),
            })
            for phone, phone_first, phone_stop in phone_ranges:
                phone_states = np.arange(phone_first * 2 + 1, phone_stop * 2 + 1, 2)
                phone_frames = np.flatnonzero(np.isin(path, phone_states))
                if len(phone_frames) == 0:
                    continue
                phone_token_ids = token_ids[phone_first:phone_stop]
                token_posteriors = []
                for local_idx, token_id in enumerate(phone_token_ids, start=phone_first):
                    token_frames = np.flatnonzero(path == local_idx * 2 + 1)
                    if len(token_frames):
                        token_posteriors.extend(probabilities[token_frames, token_id].tolist())
                all_phones.append({
                    "phoneme": phone,
                    "viseme": viseme_for(phone),
                    "start_sample": slot_start + round(int(phone_frames[0]) * frame_width_samples),
                    "end_sample": slot_start + round((int(phone_frames[-1]) + 1) * frame_width_samples),
                    "uncertainty_samples": max(1, round(frame_width_samples / 2)),
                    "mean_ctc_token_posterior": round(float(np.mean(token_posteriors)), 5) if token_posteriors else 0,
                })
        predicted_ids = logits.argmax(axis=-1).tolist()
        collapsed, previous = [], None
        for token in predicted_ids:
            if token != previous and token != blank:
                collapsed.append(next((k for k, v in vocab.items() if v == token), "?"))
            previous = token
        results.append({
            "cue_id": cue_id, "text": cue["content"], "take_kind": take_kind,
            "audio_file": entry["file"], "audio_sha256": entry.get("sha256", entry.get("output_sha256")),
            "actual_audio_samples_48khz": audio_samples_48k, "aligned_start_sample": labels[0]["start_sample"],
            "aligned_end_sample": labels[-1]["end_sample"], "mean_ctc_log_score": score,
            "greedy_phoneme_prediction": "".join(collapsed), "words": labels, "phonemes": all_phones,
        })
        print(f"{cue_id}: {len(labels)} words, confidence={np.mean([w['mean_ctc_token_posterior'] for w in labels]):.3f}, {labels[0]['start_sample']}..{labels[-1]['end_sample']}", flush=True)
    report = {
        "schema": 1, "model": "facebook/wav2vec2-xlsr-53-espeak-cv-ft",
        "model_revision": "2c733782da5604684829819a5eb744c193fe9398",
        "model_sha256": sha256(model_dir / "pytorch_model.bin"), "device": "Apple MPS",
        "sample_rate_hz": 16000, "output_sample_rate_hz": 48000,
        "method": "Epitran ind-Latn word phones + CTC Viterbi forced path; word boundaries span first-to-last target token frame",
        "results": results, "elapsed_seconds": round(time.time() - started, 3),
    }
    output = Path(args.out).expanduser().resolve(); output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(output)


if __name__ == "__main__":
    main()
