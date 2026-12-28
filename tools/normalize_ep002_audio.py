"""Create gain-adjusted WAV/MP3 delivery copies from Sound originals.
Original generated WAV and matching .dat files are preserved untouched.
"""
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
AUDIO=ROOT/'local-assets/audio/ep002'
# Gain dB chosen to bring quiet sources to a usable close-miked foley/ambience range.
GAIN_DB={
 'ambience-kitchen':32.0,
 'ambience-warung':34.0,
 'foley-footsteps':14.0,
 'foley-door':15.0,
 'foley-motorcycle':7.0,
 'foley-cardboard':2.0,
 'foley-tape':2.0,
 'foley-plastic-bag':33.0,
 'foley-dishes':12.0,
 'foley-water':28.0,
}
for name,gain in GAIN_DB.items():
 source=AUDIO/f'{name}.wav'
 if not source.is_file(): raise FileNotFoundError(source)
 wav=AUDIO/f'{name}-mix.wav'; mp3=AUDIO/f'{name}-mix.mp3'
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(source),'-af',f'volume={gain}dB','-c:a','pcm_s16le','-ar','48000','-ac','2',str(wav)],check=True)
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(wav),'-codec:a','libmp3lame','-q:a','2',str(mp3)],check=True)
 print(name, 'gain_db',gain,'wav_bytes',wav.stat().st_size,'mp3_bytes',mp3.stat().st_size)
