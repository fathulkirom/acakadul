# Local ASR draft — not an approved transcript

Source: `../Sonna_Dakocan.wav` (SHA-256 `df09d5e4815a25ae2d365d10ff07e5dc79984aee51949d22e00ea1a0246455d2`). Offline recognizer: FFmpeg 9.0.1 `whisper`/whisper.cpp filter; multilingual `large-v3-turbo`; language `id`; CPU; queue 3 seconds. Model was cached outside the repository. Model SHA-256: `1fc70f774d38eb169993ac391eea357ef47c88757ef72ee5943879b7e8e2bc69`. No API was used.

## Machine transcript chunks

Times are the recognizer's milliseconds, half-open where represented as start/end. This filter emits overlapping roughly 3-second chunks, **not word-level timestamps**. Do not treat a chunk edge as a phrase or edit boundary.

| ASR start–end (s) | Recognized text (unreviewed) |
|---|---|
| 0.000–2.980 | Di gang kami, ada satu warung dengan sistem pembayaran |
| 2.986–5.966 | yang cukup canggih bisa tunai bisa |
| 5.972–8.952 | transfer bisa juga pura-pura lupa |
| 8.959–11.959 | Nah, yang terakhir itu paling banyak |
| 11.946–14.926 | banyak peminatnya, Warung Pak Joko namanya. |
| 14.932–17.912 | Setiap pagi, warung ini dipenuhi orang-orang hebat. |
| 17.919–20.919 | Ada yang ahli politik, ahli ekonomi, bahkan |
| 20.906–23.886 | Bahkan ada yang tahu cara melunasi utang negara. |
| 23.892–26.872 | Padahal, utang kopinya sendiri |
| 26.879–28.879 | belum lunas sejak bulan lalu. |
| 28.879–29.859 | Suatu pagi, |
| 29.866–31.866 | Pak Joko mengeluarkan sebuah buku. |
| 31.866–32.846 | Awalnya, |
| 32.852–34.432 | kami kira buku menu baru. |
| 34.912–35.852 | Ternyata... |
| 35.839–37.499 | buku catatan utang. |
| 37.999–38.819 | Sejak hari itu, |
| 38.826–41.806 | banyak perubahan terjadi di gang kami. |
| 41.812–44.792 | Rasanya pesan 3 gorengan, sekarang cuma satu |
| 44.799–47.779 | yang biasanya nongkrong sampai siang mendadak sibuk kerja. |
| 47.786–50.766 | Ada juga yang lewat depan warung sambil pura-pura menikmati |
| 50.772–53.752 | padahal HP-nya mati |
| 53.759–56.739 | Saya sendiri santai saja soalnya |
| 56.746–59.726 | Siap minum kopi, saya selalu bayar. |
| 59.732–62.152 | Akhirnya, Pak Joko membuka halaman terakhir. |
| 62.719–64.399 | Loh, kok ada nama saya? |
| 65.099–65.719 | Saya perhatikan |
| 65.706–68.686 | dengan baik-baik, bukan utang kopi. |
| 68.692–69.892 | tanggorengan. |
| 69.892–71.672 | Ternyata, |
| 71.679–74.659 | Selama ini saya rajin bayar minuman, tapi lupa |
| 74.666–75.546 | bayar makanan. |
| 76.326–77.626 | Ya ampun. |
| 77.652–80.632 | Sekarang saya paham kenapa Pak Joko |
| 80.639–83.619 | lo nggak pernah ikut membahas ekonomi negara. |
| 83.626–86.586 | Ngurus ekonomi satu gang saja sudah bikin dia pulang. |
| 86.612–87.012 | Terima kasih. |

## Provisional scene-entry anchors

These are rounded to the nearest 24 fps source frame (`24 kHz / 24 fps = 1000 source samples/frame`) from recognizable ASR chunks or screenplay anchors. They are a blocking draft only; verify each spoken cue and its sample boundary from the WAV before locking the timeline. Frame numbers use half-open intervals.

| Scene | Cue for provisional entry | Approx. source time | Approx. frame | Source sample |
|---|---|---:|---:|---:|
| S01 | “Di gang kami” | 0.000 s | 0 | 0 |
| S02 | “Bisa tunai” | ~4.58 s | 110 | 110,000 |
| S03 | “Warung Pak Joko” | ~13.14 s | 315 | 315,000 |
| S04 | “Suatu pagi” | ~29.10 s | 698 | 698,000 |
| S05 | “Sejak hari itu” | ~38.00 s | 912 | 912,000 |
| S06 | “Saya sendiri santai” | ~53.76 s | 1,290 | 1,290,000 |
| S07 | “Lho, kok ada nama saya?” | ~62.72 s | 1,505 | 1,505,000 |
| S08 | “Ya ampun” | ~76.33 s | 1,832 | 1,832,000 |
| end | WAV end (not a speech boundary) | 87.440 s | 2,099 (ceiling) | 2,098,560 |

The timestamp grid is insufficient for frame-accurate shot cuts: windows can overlap and can begin before the actual recognized words. The rounded source-frame positions are reproducible candidate anchors, not measured phoneme or phrase onsets. At 48 kHz, source samples double and the video frame grid is 2000 samples/frame.

## Reconciliation needed

Compare the entire draft against `SCREENPLAY.md` and the owner WAV. Material recognizer uncertainties include the fake-phone phrase (“menikmati” vs. screenplay “menelepon”), the debt reveal (“tanggorengan” vs. “utang gorengan”), and the final phrase (“pulang” vs. screenplay “pusing”). The opening, interstitial “bahkan”, “Siap minum kopi”, and the “nama saya” reaction also need verification. Do not change story wording or use recognizer output as authority. No edit or final scene timing is approved by this draft.

## Owner wording confirmation

The owner confirmed the screenplay wording for the previously flagged material phrases: “pura-pura menelepon”, “setiap minum kopi”, “bukan utang kopi, utang gorengan”, and the ending “sudah bikin dia pusing” (not “pulang”). This resolves those lexical discrepancies in favor of the screenplay. It does **not** validate any ASR timestamp, phrase onset/offset, every other transcript line, or the provisional shot cuts. No WAV edit was made.
