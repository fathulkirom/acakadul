# EP002 — audio-derived production package

**Working title:** Suamiku Kalau Lagi Hemat

**Source:** owner-provided `EP002_narration_edit_V02.wav`

**Target:** 3D Cinematic Stickman: volumetric 3D stickman cast in a full 3D cinematic Indonesian home/street/warung; 1080×1920, 24 fps. Blender asset-preparation previews only in this stage. The active production engine remains unchanged.
**Status:** narration text and shot beats below are local-ASR drafts. Timing and final shot decisions remain to be reviewed against the WAV.

The earlier speculative story in this file was replaced after the owner pointed to the existing narration. Current content is transcribed from that recording with local Faster-Whisper small (`id`, CPU int8, word timestamps). No narration was generated. The model reliably recovered the full story, but there was no human audio audition in this session; the noted low-confidence phrases need final listening review.

## Owner-approved visual direction — EP002 assets

- Use one reusable volumetric 3D stickman master rig for Suami, Istri, Kurir and Penjaga Warung. The V14 review candidate contains all four roles on the shared 43-bone rig. Their turnarounds, expressions, joint close-ups, action previews, environment-fit sheet and one living-room integration still are available for owner review. Geometry is volumetric 3D; no SVG lines, sprites or 2D billboards. `PRODUCTION_READY` remains false pending owner approval and production-equivalent playback.
- Keep the Indonesian environment, furniture, props, materials, cinematic lighting, contact shadows, ambient occlusion, depth of field and camera movement fully 3D.
- Keep simple rounded limb/head forms, organic joint connections, armature, hand and foot IK, head control, gaze controls and restrained facial marks. Distinguish cast roles with proportion, color and a few accessories while preserving a shared stickman silhouette.
- Archive the earlier human-character work without deleting it. Stop using MakeHuman/MPFB human models for the current EP002 cast.
- Prepare per-character front, side, back, face, gaze and interaction previews, plus motion sheets. After the role and asset gates pass, prepare one living-room still integration checkpoint. Detailed pass/fail gates are in `assets/ACCEPTANCE_CRITERIA.md`.
- Continue gathering and validating free environment, prop, material and audio assets through the EP002 registry. Do not start full video production during asset preparation.
- Audit and reuse only the engine modules needed for EP002. Do not change EP001, the original narration or the active production engine. Keep full scene/video production behind the asset-preparation and owner-review gates.

## Narration transcript draft

Aku paling khawatir kalau suamiku sudah bilang mau hemat. Soalnya setiap dia berusaha menghemat uang, biasanya ada uang lebih banyak yang keluar, kayak beberapa hari lalu.

Aku cuma minta dibelikan sabun cuci piring. Warungnya juga dekat. Tinggal keluar rumah, jalan sedikit, sampai. Tapi bukan suamiku namanya, kalau urusan sederhana nggak dibikin rumit. Dia malah buka aplikasi belanja. Rebahan di sofa, serius banget mantengin HP. Aku pikir lagi nyari sabun. Ternyata lagi berjuang melawan ongkos kirim. Harga sabunnya 20 ribu. Ongkirnya 15 ribu. Dia nggak terima. Sampai akhirnya dia menemukan promo gratis ongkir dengan minimal belanja 100 ribu.

Nah, mulai dari situ aku sudah nggak tahu lagi jalan pikirannya ke mana. Yang tadinya cuma mau beli sabun, tiba-tiba tertarik sama gantungan baju lipat. Terus tempat tisu tahan air. Sikat pembersih sela jendela. Sampai alat pemisah kuning telur. Yang terakhir itu agak membingungkan. Masak mi instan aja masih suka manggil aku. Tapi ya sudahlah. Namanya juga suami.

Kadang kalau sudah pegang HP, cita-citanya tinggi sekali. Hampir satu jam dia sibuk sendiri. Sesekali senyum, sesekali mengernyit. Sampai akhirnya dia meletakkan HP dengan wajah puas. Aku pikir dia baru dapat proyek besar. Ternyata gratis ongkir.

Tiga hari kemudian rumah mulai kedatangan paket. Pagi ada kurir. Siang ada lagi. Besoknya datang lagi. Aku sampai lebih sering ketemu kurir daripada tetangga sebelah. Suamiku senang bukan main. Semua kardus dibuka. Barang-barangnya disusun di atas meja. Satu per satu dia tunjukkan ke aku, lengkap dengan cerita berapa besar diskonya. Aku manggut-manggut aja, sambil nyari sabun cuci piring. Kardus pertama nggak ada. Kardus kedua juga nggak ada. Sampai kardus terakhir dibuka, yang keluar malah alat pemisah kuning telur.

Aku lihat barangnya, terus lihat suamiku. Dia mulai nggak banyak ngomong. Pelan-pelan dia ambil HP, buka riwayat belanja, terus menggulir layarnya ke atas dan ke bawah. Lama. Ternyata sabunnya lupa dibeli. Aku pengen ketawa, tapi piring kotor di dapur sudah terlalu banyak.

Akhirnya aku kasih dia uang 20 ribu dan menyuruhnya ke warung. Nggak sampai lima menit, dia sudah pulang. Bawa sabun. Sama kembalian 2.000. Selesai. Tiga hari, empat paket, dan 100 ribu rupiah kemudian, akhirnya aku bisa cuci piring.

Sejak saat itu aku sudah nggak pernah minta dia belanja online lagi. Tapi kemarin ada paket datang. Isinya rak penyimpanan. Buat menyimpan barang-barang yang dia beli waktu lagi hemat. Aku sekarang cuma berharap raknya nggak penuh. Soalnya kalau penuh, aku tahu persis apa yang bakal dia beli berikutnya.

## Audio facts and proposed edit

- Original: 272.431542 s, 44.1 kHz, 16-bit PCM stereo, SHA-256 `d8b5af06b0fab67d386e65d36b2106475b7e62169d14a645051c3bc0600dd1f6`.
- A local silence detector found 45 pauses at 2.0 s, 15 at 2.8 s, one at 2.3 s and 14 brief pauses under 1 s. The recorded speech is kept intact.
- Candidate V01 retains 0.25 s at the start and 0.35 s at the end of each pause longer than 1 s. This removes 97.658844 s of detected silence and gives **174.772698 s (2:54.773)**. No speed change or speech deletion. The original and per-sample reversible edit map stay beside it in ignored local storage.
- YouTube currently accepts square or vertical Shorts up to three minutes. This trim fits by silence edits alone; delivery still requires visual and listening QC. [YouTube Help: three-minute Shorts](https://support.google.com/youtube/answer/15424877)

## Director/shot beats derived from narration

| Beat | Narration anchors | 3D staging and action |
|---|---|---|
| 01 | “paling khawatir” / “mau hemat” | Establish the modest Indonesian house; wife watches the husband confidently enter thrift mode |
| 02 | “sabun cuci piring” / “warungnya juga dekat” | Sink, empty soap bottle, dirty dishes; simple exterior route to nearby warung |
| 03 | “buka aplikasi belanja” through “minimal belanja 100 ribu” | Sofa phone close-up; listing price vs shipping, screen readable and generic; husband’s expression escalates |
| 04 | item list through “Namanya juga suami” | Inserts of folding hanger, waterproof tissue holder, window-gap brush and egg separator; wife’s restrained reactions |
| 05 | “Hampir satu jam” / “Ternyata gratis ongkir” | Compressed time passage with repeated phone scroll, smile/frown and a satisfied set-down |
| 06 | “Tiga hari kemudian” through “tetangga sebelah” | Three delivery visits at the porch with courier, motorbike and increasing package pile |
| 07 | “Semua kardus dibuka” through “alat pemisah kuning telur” | Package opening, four items arranged on table; wife searches each box for the missing soap; last box reveal |
| 08 | “Aku lihat barangnya” through “sabunnya lupa dibeli” | Husband checks the phone order history; wife’s eyeline moves product → husband; hold on the realization |
| 09 | “kasih dia uang 20 ribu” through “akhirnya aku bisa cuci piring” | Cash handoff, quick walk/return from warung, soap and Rp2,000 change; back to sink payoff |
| 10 | “Sejak saat itu” to end | New storage rack arrives; wife hopes it will not fill; final reaction held through the next-purchase tease |

## Remaining review points

1. Listen to the source/candidate around the four product names and the phrase “buka riwayat belanja”; correct ASR spellings without changing the spoken wording.
2. Review whether the V01 silence compression preserves the intended comic pauses; source and all removed ranges are recoverable.
3. Approve shot coverage and final picture/audio mix after seeing a rendered animatic. Exact shot boundaries should be created from the compressed audio word timestamps, not inherited from EP001.
