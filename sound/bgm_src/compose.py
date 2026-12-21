# VIVANTすごろく メインBGM（オリジナル曲）
# 中央アジアを舞台にした壮大なスパイものの雰囲気。D minor、96BPM、32小節（80秒）でループする。
# 使い方：python3 compose.py out.mid [回数]（ふつうは render.sh から呼ぶ）
# ドラマのテーマ曲のメロディはまねていない、オリジナルの曲。旋律は MEL_A・MEL_B・MEL_C、和音は PROG、楽器は INST。
import sys, random
import mido

random.seed(7)
TPB = 480                 # 1拍のtick
BPM = 96
BAR = 4 * TPB
CYCLES = int(sys.argv[2]) if len(sys.argv) > 2 else 2

# ---- 和音（1小節ずつ）----
CH = {  # 根音のピッチクラスと種類
    'Dm': (2, 'm'), 'Bb': (10, 'M'), 'C': (0, 'M'), 'F': (5, 'M'), 'Gm': (7, 'm'),
    'A': (9, 'M'), 'Dsus': (2, 's'),
}
PROG = (['Dm'] * 4 +                                              # 1-4  前奏
        ['Dm', 'Dm', 'Bb', 'C', 'Dm', 'Dm', 'Gm', 'A'] +            # 5-12 A：民族楽器風の旋律
        ['Bb', 'C', 'Dm', 'Dm', 'Bb', 'C', 'Gm', 'A'] +             # 13-20 B：ホルン
        ['Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'Gm', 'A'] +             # 21-28 C：盛り上がり
        ['Dm', 'Dm', 'Dm', 'Dsus'])                                 # 29-32 後奏
NBARS = len(PROG)
assert NBARS == 32

def chord_pcs(name):
    r, q = CH[name]
    third = {'m': 3, 'M': 4, 's': 5}[q]
    return [r, (r + third) % 12, (r + 7) % 12]

def in_range(pc, lo, hi):
    """pc（ピッチクラス）を lo〜hi に入る一番低い音に"""
    n = lo + ((pc - lo) % 12)
    return n if n <= hi else n - 12

# ---- 旋律（拍の長さ, 音） 0=休み ----
D3, E3, F3, G3, A3, Bb3, C4 = 50, 52, 53, 55, 57, 58, 60
D4, E4, F4, G4, A4, Bb4, C5, Cs4, Cs5 = 62, 64, 65, 67, 69, 70, 72, 61, 73
D5, E5, F5, G5, A5 = 74, 76, 77, 79, 81

INTRO_CALL = [  # 3-4小節：遠くから聞こえる呼びかけ
    (0, 2), (A4, 1.5), (G4, 0.5),
    (A4, 3), (0, 1),
]
MEL_A = [
    (D4, 1.5), (E4, .5), (F4, 1), (A4, 1),
    (G4, 1.5), (F4, .5), (E4, .5), (D4, .5), (E4, 1),
    (F4, 1), (G4, .5), (A4, .5), (Bb4, 1.5), (A4, .5),
    (G4, 2), (E4, 1), (C4, 1),
    (D4, 1.5), (E4, .5), (F4, 1), (A4, 1),
    (C5, 1.5), (A4, .5), (G4, .5), (F4, .5), (G4, 1),
    (Bb4, 1), (A4, .5), (G4, .5), (F4, 1), (D4, 1),
    (E4, 3), (Cs4, 1),
]
MEL_B = [
    (F4, 1), (Bb4, 1), (A4, 1), (F4, 1),
    (G4, 1.5), (A4, .5), (G4, 1), (E4, 1),
    (F4, 1), (A4, 1), (D5, 1.5), (C5, .5),
    (A4, 4),
    (Bb4, 1), (A4, 1), (G4, 1), (F4, 1),
    (E4, 1), (G4, 1), (C5, 1.5), (Bb4, .5),
    (A4, 1), (G4, 1), (F4, 1), (G4, 1),
    (A4, 2), (Cs5, 1), (E5, 1),
]
MEL_C = [
    (D5, 1.5), (E5, .5), (F5, 1), (E5, .5), (D5, .5),
    (C5, 1), (D5, 1), (F5, 2),
    (E5, 1.5), (D5, .5), (C5, 1), (A4, 1),
    (G4, 1), (C5, 1), (E5, 2),
    (F5, 1.5), (E5, .5), (D5, 1), (A5, 1),
    (G5, 1.5), (F5, .5), (E5, .5), (D5, .5), (F5, 1),
    (G5, 1), (F5, 1), (D5, 1), (Bb4, 1),
    (A4, 1), (Cs5, 1), (E5, 1), (A5, 1),
]
MEL_END = [(D5, 4), (0, 4), (0, 4), (0, 4)]

# ---- チャンネル（楽器） ----
INST = {  # ch: (program, volume, pan, reverb)
    0: (110, 100, 64, 70),   # Fiddle：民族楽器風の旋律
    1: (42, 90, 50, 75),     # Cello：旋律の1オクターブ下・持続音
    2: (48, 88, 40, 85),     # Strings：和音
    3: (43, 100, 60, 60),    # Contrabass：根音
    4: (45, 80, 80, 60),     # Pizzicato：刻み
    5: (60, 92, 88, 80),     # French Horn
    6: (52, 80, 64, 100),    # Choir Aahs
    7: (47, 100, 64, 70),    # Timpani
    8: (116, 110, 64, 55),   # Taiko
    10: (48, 100, 30, 85),   # Strings（旋律用）
    11: (61, 70, 96, 75),    # Brass Section
}
DRUM = 9

events = []  # (tick, order, message)
def ev(t, msg, order=1):
    events.append((int(t), order, msg))

def note(ch, t, dur, n, vel, hum=True, legato=0.95):
    if n == 0 or vel <= 0: return
    dt = random.randint(-6, 6) if hum and ch != DRUM else 0
    v = max(1, min(127, vel + (random.randint(-5, 5) if hum else 0)))
    on = max(0, t + dt)
    ev(on, mido.Message('note_on', channel=ch, note=n, velocity=v), 2)
    ev(on + max(10, int(dur * legato)), mido.Message('note_off', channel=ch, note=n, velocity=0), 0)

def cc(ch, t, num, val):
    ev(t, mido.Message('control_change', channel=ch, control=num, value=int(max(0, min(127, val)))), 1)

def ramp(ch, t0, t1, v0, v1, num=11, steps=16):
    for k in range(steps + 1):
        cc(ch, t0 + (t1 - t0) * k / steps, num, v0 + (v1 - v0) * k / steps)

def melody(ch, start_bar, mel, vel, octave=0, legato=0.95, accent_first=True):
    t = start_bar * BAR
    for i, (n, beats) in enumerate(mel):
        d = beats * TPB
        if n:
            v = vel + (8 if accent_first and abs((t / TPB) % 4) < 1e-6 else 0)
            note(ch, t, d, n + 12 * octave, v, legato=legato)
        t += d

def section_vel(bar):
    if bar < 4: return 0.55
    if bar < 12: return 0.7
    if bar < 20: return 0.82
    if bar < 28: return 1.0
    return 0.6

def write_cycle(off):
    """1回分（32小節）を off 小節目から書く"""
    B = lambda b: (off + b) * BAR
    # --- 旋律 ---
    melody(0, off + 2, INTRO_CALL, 70)
    melody(0, off + 4, MEL_A, 88)
    melody(1, off + 4, MEL_A, 58, octave=-1)
    melody(5, off + 12, MEL_B, 92)
    melody(1, off + 12, MEL_B, 52, octave=-1)
    melody(10, off + 20, MEL_C, 100)
    melody(5, off + 20, MEL_C, 86, octave=-1)
    melody(0, off + 20, MEL_C, 60, octave=0)          # 民族楽器風の音を少し重ねる
    melody(10, off + 28, MEL_END, 80, legato=1.0)
    # --- 和音・低音・刻み ---
    for b, name in enumerate(PROG):
        t = B(b); sv = section_vel(b)
        pcs = chord_pcs(name); root = pcs[0]
        # 低音：前奏と後奏はDの持続音
        if b < 4 or b >= 28:
            note(3, t, BAR, 38, int(85 * sv) + 20, legato=1.0)
            note(1, t, BAR, 45, int(60 * sv) + 10, legato=1.0)   # A2の5度
        else:
            note(3, t, BAR, in_range(root, 33, 44), int(90 * sv), legato=1.0)
        # 弦の和音（前奏の頭2小節は5度だけ）
        if b >= 2:
            for pc in pcs:
                note(2, t, BAR, in_range(pc, 55, 66), int(62 * sv), legato=1.0)
            note(2, t, BAR, in_range(pcs[0], 67, 78), int(50 * sv), legato=1.0)
        # ホルンの持続（Aの区間）
        if 4 <= b < 12:
            note(5, t, BAR, in_range(root, 50, 61), 52, legato=1.0)
            note(5, t, BAR, in_range(pcs[2], 55, 66), 48, legato=1.0)
        # 合唱（盛り上がり）
        if 20 <= b < 28:
            for pc in pcs:
                note(6, t, BAR, in_range(pc, 60, 71), 60, legato=1.0)
        # 金管の和音（盛り上がりの後半）
        if 24 <= b < 28:
            for pc in pcs:
                note(11, t, BAR, in_range(pc, 53, 64), 58, legato=0.9)
        # ピチカートの刻み（Bから）
        if 12 <= b < 28:
            r = in_range(root, 43, 54); fifth = in_range(pcs[2], r, r + 11); third = in_range(pcs[1], r, r + 11)
            pat = [r, r, fifth, r, r + 12, r, fifth, third]
            for k, n in enumerate(pat):
                note(4, t + k * TPB // 2, TPB // 2, n, int((70 if k % 2 == 0 else 56) * sv) + 10, legato=0.5)
        # --- 太鼓 ---
        tk = 41
        if b < 3:
            note(8, t, TPB, tk, 100); note(8, t + 2 * TPB, TPB, tk, 80)
        elif b == 3:
            for k, (pos, v) in enumerate([(0, 100), (1.5, 70), (2, 90), (2.5, 75), (3, 95), (3.25, 70), (3.5, 100), (3.75, 110)]):
                note(8, t + int(pos * TPB), TPB // 2, tk, v)
        elif b < 12:
            note(8, t, TPB, tk, 85); note(8, t + 2 * TPB, TPB, tk, 65)
            if b % 2 == 1: note(8, t + int(3.5 * TPB), TPB // 2, tk, 70)
        elif b < 20:
            for pos, v in [(0, 100), (1.5, 72), (2, 90), (3, 80), (3.5, 78)]:
                note(8, t + int(pos * TPB), TPB // 2, tk, v)
        elif b < 28:
            for pos, v in [(0, 118), (0.5, 80), (1.5, 85), (2, 108), (2.5, 80), (3, 95), (3.5, 100)]:
                note(8, t + int(pos * TPB), TPB // 2, tk, v)
            note(DRUM, t, TPB, 35, 100, hum=False)             # 低いバスドラムを重ねる
        else:
            if b in (28, 30): note(8, t, TPB, tk, 80 - (b - 28) * 12)
        # --- ティンパニ ---
        tr = in_range(root, 40, 51)
        if 20 <= b < 28:
            note(7, t, TPB, tr, 95)
        if b in (3, 11, 19, 27):            # 区切りのロール
            tb = t + 2 * TPB
            for k in range(16):
                note(7, tb + k * TPB // 8, TPB // 8, 45 if root == 9 else 38, 50 + k * 4, hum=False)
    # シンバル
    note(DRUM, B(12), 4 * TPB, 49, 70, hum=False)
    note(DRUM, B(20), 4 * TPB, 49, 110, hum=False)
    note(DRUM, B(20), 4 * TPB, 57, 90, hum=False)
    for k in range(16):  # 盛り上がり前のシンバルロール
        note(DRUM, B(19) + 2 * TPB + k * TPB // 8, TPB // 8, 51, 30 + k * 5, hum=False)
    # 表情（音量の山）
    ramp(2, B(0), B(4), 60, 95); ramp(2, B(19), B(20), 95, 120); ramp(2, B(28), B(32), 115, 70)
    ramp(10, B(28), B(29) + 3 * TPB, 110, 60)
    ramp(0, B(2), B(4), 80, 110)

mid = mido.MidiFile(ticks_per_beat=TPB)
track = mido.MidiTrack(); mid.tracks.append(track)
track.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
for ch, (prog, vol, pan, rev) in INST.items():
    ev(0, mido.Message('program_change', channel=ch, program=prog), 0)
    cc(ch, 0, 7, vol); cc(ch, 0, 10, pan); cc(ch, 0, 91, rev); cc(ch, 0, 93, 20); cc(ch, 0, 11, 100)
cc(DRUM, 0, 7, 100); cc(DRUM, 0, 91, 70)
for c in range(CYCLES):
    random.seed(7)          # どの回も同じゆらぎにして、ループの継ぎ目をなめらかにする
    write_cycle(c * NBARS)
# 最後に余韻のための空白（4秒）
end_t = CYCLES * NBARS * BAR + 2 * BAR
events.sort(key=lambda e: (e[0], e[1]))
last = 0
for t, _, msg in events:
    track.append(msg.copy(time=t - last)); last = t
track.append(mido.MetaMessage('end_of_track', time=max(0, end_t - last)))
mid.save(sys.argv[1])
print('cycle seconds', NBARS * 4 * 60 / BPM, 'events', len(events))
