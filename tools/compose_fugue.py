#!/usr/bin/env python3
"""Compose a short original three-voice fugue in D minor and write it as MusicXML.

The subject, answer, countersubject and several passages are written by hand
(see HAND below). The remaining free voices are filled in by a beam search over
an eighth-note grid that follows a hand-written harmony plan and the usual rules
of tonal counterpoint: chord tones on beats, passing/neighbour notes off the beat,
no parallel fifths or octaves, no voice crossing, sensible leaps and spacing.
`check()` then re-verifies the whole piece, hand-written parts included.

Usage: python3 tools/compose_fugue.py [out.musicxml]
"""
import sys

# ---------------------------------------------------------------- pitch helpers
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def midi(tok):
    """'C#4' -> 61, 'Bb3' -> 58."""
    letter, rest = tok[0], tok[1:]
    alt = 0
    while rest and rest[0] in '#b':
        alt += 1 if rest[0] == '#' else -1
        rest = rest[1:]
    return 12 * (int(rest) + 1) + NAMES[letter] + alt


FREE = 'free'


def line(text):
    """'A4:2 D5:2 F5 E5' -> list of eighth-slots (pitch or None); ':n' = n eighths, 'r' = rest, '_' = left to the search."""
    out = []
    for tok in text.split():
        name, _, d = tok.partition(':')
        d = int(d) if d else 1
        p = None if name == 'r' else FREE if name == '_' else midi(name)
        out += [p] * d
    return out


# ---------------------------------------------------------------- the plan
BARS = 21
STEPS = BARS * 8

CH = {  # chord pitch classes
    'Dm': {2, 5, 9}, 'A': {9, 1, 4}, 'A7': {9, 1, 4, 7}, 'Gm': {7, 10, 2}, 'Bb': {10, 2, 5},
    'F': {5, 9, 0}, 'C': {0, 4, 7}, 'C7': {0, 4, 7, 10}, 'Am': {9, 0, 4}, 'E': {4, 8, 11},
    'E7': {4, 8, 11, 2}, 'Bdim': {11, 2, 5}, 'D': {2, 6, 9}, 'D7': {2, 6, 9, 0}, 'Cm': {0, 3, 7},
}
# one chord per quarter (a list of two means one per eighth)
HARM = {
    1: ['Dm', 'Dm', 'Gm', ['Gm', 'Dm']], 2: [['A7', 'Dm'], ['Gm', 'A7'], 'A', 'Dm'],
    3: ['Dm', 'Dm', 'Dm', 'Dm'], 4: ['E', 'E7', 'E', 'Am'],
    5: ['Dm', 'A', 'Gm', ['Gm', 'Dm']], 6: [['A7', 'Dm'], ['Gm', 'A7'], 'A7', 'Dm'],
    7: ['Dm', 'Gm', 'C7', 'F'], 8: ['Bb', 'Gm', 'C', 'C7'],
    9: ['F', 'F', 'Bb', 'Gm'], 10: ['C', 'C7', 'C', 'F'],
    11: ['F', 'Dm', 'Bdim', 'E'], 12: ['Am', 'Dm', 'E', 'E7'],
    13: ['Am', 'E', 'Dm', 'Dm'], 14: ['E', 'E7', 'E', 'Am'],
    15: ['Gm', 'D', 'Cm', 'Cm'], 16: ['D', 'D7', 'D', 'Gm'],
    17: ['Dm', 'A', 'Gm', ['Gm', 'Dm']], 18: [['A7', 'Dm'], ['Gm', 'A7'], 'A', 'Dm'],
    19: ['Dm', 'Dm', 'Gm', ['Gm', 'Dm']], 20: [['A7', 'Dm'], ['Gm', 'A7'], 'A7', 'Dm'], 21: ['D', 'D', 'D', 'D'],
}
D_MIN = {2, 4, 5, 7, 9, 10, 0, 1}            # natural minor + C#
F_MAJ = {5, 7, 9, 10, 0, 2, 4}
A_MIN = {9, 11, 0, 2, 4, 5, 7, 8}
G_MIN = {7, 9, 10, 0, 2, 3, 5, 6}
KEY = {**{b: D_MIN for b in range(1, 7)}, 7: F_MAJ, 8: F_MAJ, 9: F_MAJ, 10: F_MAJ, 11: A_MIN, 12: A_MIN,
       13: A_MIN, 14: A_MIN, 15: G_MIN, 16: G_MIN, **{b: D_MIN for b in range(17, 21)}, 21: D_MIN | {6}}
LEADING = {**{b: 1 for b in range(1, 7)}, 7: 4, 8: 4, 9: 4, 10: 4, 11: 8, 12: 8, 13: 8, 14: 8, 15: 6, 16: 6,
           **{b: 1 for b in range(17, 22)}}
PEDAL_BARS = {19, 20}

SUBJECT = 'D4:2 A4:2 Bb4 A4 G4 F4 | E4 F4 G4 E4 C#4:2 D4:2'
# Hand-written music. None = filled in by the search. 'r:8' = a bar's rest.
HAND = {
    'S': {
        1: 'r:8', 2: 'r:8',
        3: 'A4:2 D5:2 F5 E5 D5 C5', 4: 'B4 C5 D5 B4 G#4:2 A4:2',            # answer (tonal)
        5: 'F5 E5 C#5:2 D5:2 Bb4 A4', 6: 'G4 F4 Bb4 A4 G4:2 F4:2',
        7: 'F5 E5 D5 C5 Bb4 G4 A4 C5',                                        # episode 1
        9: 'A4 C5 F5 D5 F5:2 G5 F5', 10: 'E5:2 G5 F5 E5 D5 C5:2',
        14: '_:6 C5:2',
        15: 'G4:2 D5:2 Eb5 D5 C5 Bb4', 16: 'A4 Bb4 C5 A4 F#4:2 G4:2',        # subject, G minor
        19: 'D5:2 A5:2 Bb5 A5 G5 F5', 20: 'E5 F5 G5 E5 C#5:2 D5:2',           # last entry, over the pedal
        21: 'F#5:8',                                                           # Picardy third
    },
    'A': {
        1: 'D4:2 A4:2 Bb4 A4 G4 F4', 2: 'E4 F4 G4 E4 C#4:2 D4:2',            # subject
        3: 'F4 E4 D4 F4 A4:2 F4:2', 4: 'G#4:2 B3 D4 E4:2 C4 E4',             # countersubject
        5: 'A4:2 E4 G4 G4:2 D4:2', 6: 'C#4 D4 D4 C#4 E4:2 D4:2',
        7: 'A4:2 Bb4 G4 E4:2 F4:2',
        9: 'F4:2 C5:2 D5 C5 Bb4 A4', 10: 'G4 A4 Bb4 G4 E4:2 F4:2',           # subject, F major
        21: 'A4:8',
    },
    'B': {
        1: 'r:8', 2: 'r:8', 3: 'r:8', 4: 'r:8',
        5: 'D3:2 A3:2 Bb3 A3 G3 F3', 6: 'E3 F3 G3 E3 C#3:2 D3:2',            # subject
        7: 'D3 F3 G2 Bb2 C3 Bb2 A2 F2', 8: 'Bb2 D3 G2 Bb2 C3 D3 E3 C3',
        9: 'F3:2 A2:2 Bb2:2 G2:2', 10: 'E3 C3 E3 G3 C3:2 F2:2',
        11: 'F2:2 D3:2 B2:2 E3:2', 12: 'A2:2 D3:2 E3:2 E2:2',
        13: 'A2:2 E3:2 F3 E3 D3 C3', 14: 'B2 C3 D3 B2 G#2:2 A2:2',            # subject, A minor
        15: 'G2:2 F#2:2 Eb3:2 C3:2', 16: 'D3:2 F#2:2 D2:2 G2:2',
        17: 'D3:2 A3:2 Bb3 A3 G3 F3', 18: 'E3 F3 G3 E3 C#3:2 D3:2',          # subject, home key
        19: 'D2:8', 20: 'D2:8', 21: 'D2:8',                                    # tonic pedal
    },
}
SECTIONS = {1: '呈示部', 7: '插段一', 9: '中段・F 大調', 11: '插段二', 13: '中段・A 小調',
            15: 'G 小調', 17: '再現・D 小調', 19: '尾聲'}
VOICES = ['S', 'A', 'B']
RANGE = {'S': (60, 82), 'A': (53, 74), 'B': (36, 62)}
CENTER = {'S': 71, 'A': 64}


def chord_at(i):
    bar, q, e = i // 8 + 1, (i % 8) // 2, i % 2
    c = HARM[bar][q]
    return CH[c[e] if isinstance(c, list) else c]


def fixed_lines():
    lines = {}
    for v in VOICES:
        arr = [None] * STEPS
        free = [True] * STEPS
        for bar, text in HAND[v].items():
            slots = line(text)
            assert len(slots) == 8, (v, bar, len(slots))
            for j, p in enumerate(slots):
                if p == FREE:
                    continue
                arr[(bar - 1) * 8 + j] = p
                free[(bar - 1) * 8 + j] = False
        lines[v] = (arr, free)
    return lines


# ---------------------------------------------------------------- rules
CONS = {0, 3, 4, 7, 8, 9}
CONFLICT = {8: 7, 1: 0, 6: 5, 11: 10, 10: 11, 3: 4}
AUG2 = {(5, 8), (10, 1), (3, 6), (8, 5), (1, 10), (6, 3)}


def vertical_ok(lo, hi, lowest, chord=None):
    iv = (hi - lo) % 12
    if iv in CONS:
        return True
    if iv == 5 and not lowest:         # a fourth is fine between upper voices
        return True
    # tritones and sevenths that are both tones of a seventh or diminished chord
    return chord is not None and len(chord) >= 3 and lo % 12 in chord and hi % 12 in chord and iv != 5 and (
        len(chord) == 4 or chord in (CH['Bdim'],))


def melodic_cost(a, b):
    if a is None or b is None:
        return 0.0
    d = abs(b - a)
    if (a % 12, b % 12) in AUG2 and d == 3:
        return None
    if d == 6 or d > 12 or d in (10, 11):
        return None
    return {0: 0.9, 1: 0.0, 2: 0.0, 3: 0.7, 4: 0.7, 5: 1.4, 7: 2.0, 8: 2.6, 9: 3.0, 12: 3.2}[d]


# ---------------------------------------------------------------- search
def solve(beam_width=400):
    lines = fixed_lines()
    free_voices = [v for v in ('S', 'A')]
    beam = [(0.0, [], (False, False))]   # (cost, path of (S, A) per eighth, non-chord-tone flags)
    for i in range(STEPS):
        bar = i // 8 + 1
        on_beat = i % 2 == 0
        chord = chord_at(i)
        scale = (KEY[bar] | chord) - {CONFLICT[c] for c in chord if c in CONFLICT}
        bass = lines['B'][0][i]
        prev_bass = lines['B'][0][i - 1] if i else None
        cands = {}
        for v in free_voices:
            arr, free = lines[v]
            if not free[i]:
                cands[v] = [arr[i]]
                continue
            lo, hi = RANGE[v]
            cs = [p for p in range(lo, hi + 1) if p % 12 in scale]
            if bar == 21 and i % 8:           # final chord is held
                cs = ['HOLD']
            cands[v] = cs
        new = {}
        for cost, path, ncts in beam:
            prev = path[-1] if path else (None, None)
            prev2 = path[-2] if len(path) > 1 else (None, None)
            for s in cands['S']:
                if s == 'HOLD':
                    s = prev[0]
                for a in cands['A']:
                    if a == 'HOLD':
                        a = prev[1]
                    c = step_cost(i, bar, on_beat, chord, s, a, bass, prev, prev2, prev_bass, ncts, lines)
                    if c is None:
                        continue
                    total, flags = c
                    key = (s, a, prev[0], prev[1], flags)
                    nc = cost + total
                    if key not in new or new[key][0] > nc:
                        new[key] = (nc, path + [(s, a)], flags)
        if not new:
            raise SystemExit(f'no solution at bar {bar}, eighth {i % 8 + 1}')
        beam = sorted(new.values(), key=lambda x: x[0])[:beam_width]
    best = beam[0]
    print(f'search cost {best[0]:.1f}', file=sys.stderr)
    out = {'S': [p[0] for p in best[1]], 'A': [p[1] for p in best[1]], 'B': lines['B'][0]}
    return out


def step_cost(i, bar, on_beat, chord, s, a, bass, prev, prev2, prev_bass, ncts, lines):
    total = 0.0
    flags = [False, False]
    cur = {'S': s, 'A': a}
    for k, v in enumerate(('S', 'A')):
        p = cur[v]
        arr, free = lines[v]
        if p is None:
            continue
        pp, ppp = prev[k], prev2[k]
        if free[i]:
            ct = p % 12 in chord
            m = melodic_cost(pp, p)
            if m is None:
                return None
            # a non-chord tone must be approached by step; on the beat only chord tones
            if not ct:
                if on_beat or pp is None or abs(p - pp) > 2 or p == pp:
                    return None
                flags[k] = True
                total += 0.3
            # leave a non-chord tone by step
            if ncts[k] and (pp is None or abs(p - pp) > 2 or p == pp):
                return None
            # after a big leap, turn back
            if pp is not None and ppp is not None and abs(pp - ppp) >= 5 and (p - pp) * (pp - ppp) > 0:
                total += 2.5
            if pp is not None and p == pp:
                others_move = any(lines[o][0][i] is not None and i and lines[o][0][i] != lines[o][0][i - 1]
                                  for o in ('S', 'A', 'B') if o != v and not lines[o][1][i])
                total += 1.4 if on_beat else (0.0 if others_move else 0.7)
            elif pp is not None and not on_beat:
                total += 0.25
            total += m
            total += abs(p - CENTER[v]) * 0.04
            if bar == 21 and i % 8 == 0 and p % 12 not in chord:
                return None
    # voice order and spacing (hand-written pairs are left as written)
    fs, fa = lines['S'][1][i], lines['A'][1][i]
    if s is not None and a is not None and (fs or fa):
        if s <= a or s - a > 17:
            return None
        total += max(0, s - a - 12) * 0.8
    if a is not None and bass is not None and fa:
        if a <= bass or (a - bass > 28 and bar not in PEDAL_BARS):
            return None
        if bar not in PEDAL_BARS:
            total += max(0, a - bass - 21) * 0.5
    if s is not None and bass is not None and fs and s <= bass:
        return None
    if a is None and s is not None and bass is not None and s - bass > 26:
        total += 2
    # vertical consonance
    voices_now = [(n, p) for n, p in (('S', s), ('A', a), ('B', bass)) if p is not None]
    lowest = min(p for _, p in voices_now) if voices_now else None
    prevs = {'S': prev[0], 'A': prev[1], 'B': prev_bass}
    free_now = {'S': lines['S'][1][i], 'A': lines['A'][1][i], 'B': False}
    free_prev = {'S': i > 0 and lines['S'][1][i - 1], 'A': i > 0 and lines['A'][1][i - 1], 'B': False}
    for x in range(len(voices_now)):
        for y in range(x + 1, len(voices_now)):
            (n1, p1), (n2, p2) = voices_now[x], voices_now[y]
            if not (free_now[n1] or free_now[n2] or free_prev[n1] or free_prev[n2]):
                continue
            if bar in PEDAL_BARS and 'B' in (n1, n2):
                continue
            lo_, hi_ = sorted((p1, p2))
            if (free_now[n1] or free_now[n2]) and not vertical_ok(lo_, hi_, lo_ == lowest, chord):
                if on_beat:
                    return None
                # off the beat: someone has to be moving by step into the dissonance
                stepped = any(prevs[n] is not None and 0 < abs(p - prevs[n]) <= 2 for n, p in ((n1, p1), (n2, p2)))
                if not stepped:
                    return None
                total += 0.6
            # parallel fifths / octaves
            q1, q2 = prevs[n1], prevs[n2]
            if q1 is not None and q2 is not None and q1 != p1 and q2 != p2:
                if (p1 - q1) * (p2 - q2) > 0:
                    if (abs(p1 - p2) % 12) in (0, 7) and (abs(q1 - q2) % 12) == (abs(p1 - p2) % 12):
                        return None
                    # hidden fifth/octave in the outer voices with a leap in the upper voice
                    if {n1, n2} == {'S', 'B'} and (abs(p1 - p2) % 12) in (0, 7):
                        up = p1 if n1 == 'S' else p2
                        uq = q1 if n1 == 'S' else q2
                        if abs(up - uq) > 2:
                            total += 3
    # don't double the leading tone on the beat
    if on_beat:
        lt = LEADING[bar]
        if sum(1 for _, p in voices_now if p % 12 == lt) > 1:
            total += 3
        # prefer contrary or oblique motion against the bass
        for k, p in enumerate((s, a)):
            if p is not None and prev[k] is not None and bass is not None and prev_bass is not None:
                if (p - prev[k]) * (bass - prev_bass) < 0:
                    total -= 0.3
    return total, (flags[0], flags[1])


# ---------------------------------------------------------------- full re-check
def check(music):
    problems = []
    order = ['S', 'A', 'B']
    for i in range(STEPS):
        bar, pos = i // 8 + 1, i % 8 + 1
        chord = chord_at(i)
        now = [(v, music[v][i]) for v in order if music[v][i] is not None]
        lowest = min((p for _, p in now), default=None)
        for x in range(len(now)):
            for y in range(x + 1, len(now)):
                (n1, p1), (n2, p2) = now[x], now[y]
                if bar in PEDAL_BARS and 'B' in (n1, n2):
                    continue
                lo_, hi_ = sorted((p1, p2))
                if not vertical_ok(lo_, hi_, lo_ == lowest, chord) and i % 2 == 0:
                    problems.append(f'bar {bar}.{pos}: {n1}/{n2} dissonant on the beat')
                if i:
                    q1, q2 = music[n1][i - 1], music[n2][i - 1]
                    if None not in (q1, q2) and q1 != p1 and q2 != p2 and (p1 - q1) * (p2 - q2) > 0:
                        if (abs(p1 - p2) % 12) in (0, 7) and abs(q1 - q2) % 12 == abs(p1 - p2) % 12:
                            problems.append(f'bar {bar}.{pos}: parallel {"octaves" if abs(p1 - p2) % 12 == 0 else "fifths"} {n1}/{n2}')
        if music['S'][i] is not None and music['A'][i] is not None and music['S'][i] <= music['A'][i]:
            problems.append(f'bar {bar}.{pos}: S/A crossed')
        if music['A'][i] is not None and music['B'][i] is not None and music['A'][i] <= music['B'][i]:
            problems.append(f'bar {bar}.{pos}: A/B crossed')
    return problems


# ---------------------------------------------------------------- MusicXML
STEP_OF = {0: ('C', 0), 1: ('C', 1), 2: ('D', 0), 3: ('E', -1), 4: ('E', 0), 5: ('F', 0), 6: ('F', 1),
           7: ('G', 0), 8: ('G', 1), 9: ('A', 0), 10: ('B', -1), 11: ('B', 0)}
TYPE = {1: ('eighth', 0), 2: ('quarter', 0), 3: ('quarter', 1), 4: ('half', 0), 6: ('half', 1), 8: ('whole', 0)}


def split_run(start, length):
    """Split a held note starting at eighth `start` (within the bar) into notatable, beat-aligned pieces."""
    pieces, o = [], start
    while length > 0:
        for d in (8, 6, 4, 3, 2, 1):
            ok = d <= length and o + d <= 8 and (
                (d == 8 and o == 0) or (d == 6 and o in (0, 2)) or (d == 4 and o in (0, 4)) or
                (d == 3 and o % 2 == 0) or (d == 2 and o % 2 == 0) or d == 1)
            if ok:
                pieces.append(d)
                o += d
                length -= d
                break
    return pieces


def bar_events(slots, held_from_prev, continues=False):
    """slots: 8 pitches/None for one bar -> list of (pitch|None, eighths, tie_start, tie_stop)."""
    runs, j = [], 0
    while j < 8:
        k = j
        while k + 1 < 8 and slots[k + 1] == slots[j]:
            k += 1
        runs.append((j, k - j + 1, slots[j]))
        j = k + 1
    ev = []
    for idx, (start, length, p) in enumerate(runs):
        parts = split_run(start, length)
        for n, d in enumerate(parts):
            tie_stop = n > 0 or (idx == 0 and held_from_prev and p is not None)
            tie_start = n < len(parts) - 1
            ev.append([p, d, tie_start, tie_stop])
    if continues and ev:
        ev[-1][2] = True
    return ev


def to_musicxml(music, title):
    parts = [('S', '女高音', 'G', 2, 'up'), ('A', '中音', 'G', 2, 'down'), ('B', '低音', 'F', 4, None)]
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">',
           '<score-partwise version="4.0">',
           f'  <work><work-title>{title}</work-title></work>',
           '  <identification><creator type="composer">Claude（原創）</creator>'
           '<rights>原創作品，可自由使用（CC0）</rights></identification>',
           '  <part-list>']
    for pid, name, *_ in parts:
        out.append(f'    <score-part id="P{pid}"><part-name>{name}</part-name></score-part>')
    out.append('  </part-list>')
    for pid, name, clef, line_no, stem in parts:
        out.append(f'  <part id="P{pid}">')
        arr = music[pid]
        for bar in range(1, BARS + 1):
            slots = arr[(bar - 1) * 8: bar * 8]
            prev_last = arr[(bar - 1) * 8 - 1] if bar > 1 else None
            # a note continues over the bar line only when the bar starts with the same pitch and it was held
            held = prev_last is not None and slots[0] == prev_last and pid == 'B' and bar in (20, 21)
            if pid != 'B' and bar == 21:
                held = False
            out.append(f'    <measure number="{bar}">')
            if bar == 1:
                out.append('      <attributes><divisions>2</divisions><key><fifths>-1</fifths><mode>minor</mode></key>'
                           f'<time><beats>4</beats><beat-type>4</beat-type></time><clef><sign>{clef}</sign><line>{line_no}</line></clef></attributes>')
                if pid == 'S':
                    out.append('      <direction placement="above"><direction-type><metronome><beat-unit>quarter</beat-unit>'
                               '<per-minute>76</per-minute></metronome></direction-type><sound tempo="76"/></direction>')
            if pid == 'S' and bar in SECTIONS:
                out.append(f'      <direction placement="above"><direction-type><rehearsal>{SECTIONS[bar]}</rehearsal></direction-type></direction>')
            nxt = arr[bar * 8] if bar < BARS else None
            evs = bar_events(slots, held, continues=pid == 'B' and bar in (19, 20) and nxt == slots[-1])
            if all(p is None for p, *_ in evs):
                out.append('      <note><rest measure="yes"/><duration>8</duration><voice>1</voice></note>')
                out.append('    </measure>')
                continue
            pos = 0
            for idx, (p, d, ts, tp) in enumerate(evs):
                typ, dot = TYPE[d]
                # beam pairs of eighths inside one beat
                beam = ''
                if d == 1 and p is not None:
                    mate = idx + 1 if pos % 2 == 0 else idx - 1
                    if 0 <= mate < len(evs) and evs[mate][1] == 1 and evs[mate][0] is not None:
                        beam = '<beam number="1">begin</beam>' if pos % 2 == 0 else '<beam number="1">end</beam>'
                if p is None:
                    out.append(f'      <note><rest/><duration>{d}</duration><voice>1</voice><type>{typ}</type>{"<dot/>" * dot}</note>')
                else:
                    step, alter = STEP_OF[p % 12]
                    octave = (p - (alter or 0)) // 12 - 1
                    st = stem or ('up' if p < 50 else 'down')
                    ties = ('<tie type="stop"/>' if tp else '') + ('<tie type="start"/>' if ts else '')
                    tied = ('<tied type="stop"/>' if tp else '') + ('<tied type="start"/>' if ts else '')
                    out.append(f'      <note><pitch><step>{step}</step>{f"<alter>{alter}</alter>" if alter else ""}'
                               f'<octave>{octave}</octave></pitch><duration>{d}</duration>{ties}<voice>1</voice>'
                               f'<type>{typ}</type>{"<dot/>" * dot}<stem>{st}</stem>{beam}'
                               f'{f"<notations>{tied}</notations>" if tied else ""}</note>')
                pos += d
            if bar == BARS:
                out.append('      <barline location="right"><bar-style>light-heavy</bar-style></barline>')
            out.append('    </measure>')
        out.append('  </part>')
    out.append('</score-partwise>')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    music = solve()
    probs = check(music)
    for p in probs:
        print('CHECK:', p, file=sys.stderr)
    for v in VOICES:
        names = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'G#', 'A', 'Bb', 'B']
        for bar in range(1, BARS + 1):
            seg = music[v][(bar - 1) * 8: bar * 8]
            print(v, bar, ' '.join('.' if p is None else f'{names[p % 12]}{p // 12 - 1}' for p in seg), file=sys.stderr)
    xml = to_musicxml(music, '原創賦格《燈影》D 小調三聲部')
    path = sys.argv[1] if len(sys.argv) > 1 else 'fugue.musicxml'
    with open(path, 'w', encoding='utf-8') as f:
        f.write(xml)
    print(f'wrote {path}; {len(probs)} problem(s)', file=sys.stderr)
