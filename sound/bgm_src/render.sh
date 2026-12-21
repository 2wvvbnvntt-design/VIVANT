#!/bin/sh
# BGM（sound/bgm.m4a）を作り直すスクリプト
# 必要なもの：python3 と mido（pip install mido）、fluidsynth と音源 FluidR3_GM.sf2（apt install fluidsynth fluid-soundfont-gm）、ffmpeg
# 使い方：sound/bgm_src で sh render.sh を実行すると ../bgm.m4a ができる
set -e
cd "$(dirname "$0")"
SF2=${SF2:-/usr/share/sounds/sf2/FluidR3_GM.sf2}
# 同じ曲を3回続けて書き出し、2回目だけを切り出す（前の回の余韻が頭に入るので、ループの継ぎ目がなめらかになる）
python3 compose.py song.mid 3
fluidsynth -ni -q -g 0.45 -r 44100 \
  -o synth.reverb.active=1 -o synth.chorus.active=1 -o synth.reverb.room-size=0.75 \
  -o synth.reverb.damp=0.35 -o synth.reverb.width=0.9 -o synth.reverb.level=0.8 \
  -F song.wav "$SF2" song.mid
# 1回分＝80秒＝3528000サンプル（44.1kHz）。曲の長さを変えたら index.html の BGM_LOOP_SEC も合わせる
ffmpeg -hide_banner -loglevel error -y -i song.wav -af "atrim=start_sample=3528000:end_sample=7056000,asetpts=N/SR/TB" loop.wav
# 音の大きさを -18 LUFS にそろえて、AAC（.m4a）にする
I=$(ffmpeg -hide_banner -i loop.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-18-($I),2))")
ffmpeg -hide_banner -loglevel error -y -i loop.wav -af "volume=${G}dB" -c:a aac -b:a 160k -movflags +faststart ../bgm.m4a
rm -f song.mid song.wav loop.wav
echo "../bgm.m4a を作りました"
