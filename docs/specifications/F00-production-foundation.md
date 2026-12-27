# F00 — Production Foundation (draf)
F00.01 Windows 16 GB RAM, GTX 1660 Super 6 GB; render lokal.
F00.02 1920x1080, 16:9, 24 fps, WAV 48 kHz, image sequence, MP4 H.264, SRT. 4K opsional.
F00.03 Aset parametrik, reusable, versioned, reproducible.
F00.04 Mandat AGENTS.md.
F00.05 Gate teknis, visual, motion, audio, film.
F00.06 Blender Python API, BMesh, Geometry Nodes, Rigify, Actions/NLA/IK, shader nodes, Eevee/Cycles, AgX, compositor, FFmpeg, NumPy/SciPy, Pydantic, SQLite, pytest, Git. Versi belum dikunci.
F00.07 Folder config, docs, schemas, engine, assets, production, tests, benchmarks, scripts, cache, output. Cache/render besar tidak masuk Git.
F00.08 Meter, Z up, karakter menghadap -Y, origin tengah kaki, ground Z=0, radian API, scale normal sebelum rig. Pintu referensi 0.8x2 m, meja 0.75 m, kursi 0.45 m.
F00.09 ID aset kategori+nama+nomor, versi, dimensi, LOD, pivot, material, titik interaksi, sumber/lisensi, status.
F00.10 Kontrak EpisodeSpec/SequenceSpec/SceneSpec/ShotSpec/ActionSpec/FrameSpec; schema belum final.
F00.11 Timeline rasional, frame integer, 48000 Hz, 2000 sampel/frame pada 24 fps. Narasi final sebelum timing lock.
F00.12 Hipotesis triangle: properti 100–1500, furnitur 500–5000, karakter utama 5000–25000, pendukung 2000–10000, kendaraan 2000–15000, bangunan 2000–20000, vegetasi 100–3000. Benchmark wajib.
F00.13 Draft 480p, preview 720p, final 1080p Eevee, hero Eevee/Cycles. Durasi render = frame count x waktu/frame.
F00.14 Render per shot ke image sequence; checkpoint hash spesifikasi, versi aset, konfigurasi, frame valid, error; resume dan invalidasi dependensi.
F00.15 Perencanaan oleh tim kreatif; implementasi OpenCode; produksi berulang Python/Blender.
F00.16 Acceptance: struktur, schema, ID/versi, koordinat, sinkronisasi, resume, render parsial, resource monitoring, izin biaya, lisensi, reproduksibilitas. Belum diuji.