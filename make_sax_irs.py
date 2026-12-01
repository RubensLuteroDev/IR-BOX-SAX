"""Gera IRs para sax alto captado com Shure SM57 no M-VAVE IR BOX.

Cada IR = (curva do microfone-alvo / curva do SM57) x EQ de limpeza para sax.
As curvas sao aproximacoes da resposta de frequencia on-axis publicada pelos
fabricantes (magnitude apenas). Isso muda o timbre na direcao do microfone-alvo;
nao reproduz transientes, diagrama polar nem o pre/valvula do microfone real.

Formato de saida (o que o IR BOX usa): WAV mono, 44.1 kHz, 24-bit, 2048 amostras.
A energia de cada IR e espalhada em ~6 ms (spread) para caber mais nivel sob o pico
de 0 dBFS. Todos saem com o mesmo nivel medio entre 200 Hz e 4 kHz (o maximo que o
IR mais limitado permite), para os presets terem volume parecido.

  tools\\.venv\\Scripts\\python make_sax_irs.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools" / "scripts"))
from irbox.ir_convert import export_wav  # noqa: E402

RATE = 44100
TAPS = 2048
NFFT = 1 << 15
OUT = HERE / "IRs_SAX"

# ---------------------------------------------------------------- curvas (Hz: dB)
# Aproximacoes das cartas de resposta on-axis publicadas.
SM57 = {20: -20, 40: -12, 60: -8, 100: -4, 150: -2, 200: -1, 300: 0, 1000: 0, 2000: 1,
        3000: 3, 4000: 4.5, 5000: 5, 6000: 5, 7000: 3.5, 8000: 3, 9000: 3.5, 10000: 2,
        12000: -1, 14000: -5, 16000: -10, 20000: -18}
MICS = {
    "U87":  {20: -2, 40: -1, 100: 0, 1000: 0, 3000: 0.5, 5000: 1, 8000: 2.5, 10000: 3,
             12000: 2, 15000: 0, 18000: -3, 20000: -6},
    "C414": {20: -2, 40: -1, 100: 0, 1000: 0, 2000: 0.5, 3000: 1.5, 5000: 3, 7000: 4,
             10000: 4, 12000: 3, 15000: 1, 20000: -3},
    "R121": {20: 0, 1000: 0, 2000: -0.3, 4000: -1, 6000: -2, 8000: -3, 10000: -5,
             12000: -8, 15000: -12, 20000: -18},
    "U47":  {20: 0, 40: 1, 200: 1, 500: 0.5, 1000: 0, 3000: 1, 5000: 2, 7000: 3, 9000: 2,
             12000: -1, 15000: -4, 20000: -9},
    "MD421": {20: -10, 40: -6, 100: -2, 200: 0, 1000: 0, 2000: 1, 3000: 2, 4000: 3.5,
              5000: 4, 6000: 3, 8000: 1, 10000: 0, 12000: -2, 15000: -6, 20000: -14},
    "RE20": {20: -2, 40: -1, 100: 0, 3000: 0, 6000: -0.5, 8000: -1.5, 10000: -3,
             12000: -5, 15000: -8, 20000: -14},
    "C4038": {20: 0, 1000: 0, 3000: -1, 5000: -3, 8000: -6, 10000: -8, 12000: -11,
              15000: -15, 20000: -22},
}


def curve_db(f, pts):
    xs = np.log10(np.array(sorted(pts)))
    ys = np.array([pts[k] for k in sorted(pts)], dtype=float)
    return np.interp(np.log10(np.maximum(f, 1.0)), xs, ys)


# ---------------------------------------------------------------- filtros (dB)
def hp(f, fc, n=2):
    return -10 * np.log10(1 + (fc / np.maximum(f, 1e-3)) ** (2 * n))


def lp(f, fc, n=2):
    return -10 * np.log10(1 + (f / fc) ** (2 * n))


def bell(f, fc, g, q):
    width_oct = 1.0 / q  # aproximacao: Q 1.4 ~ 0.7 oitava
    x = np.log2(np.maximum(f, 1e-3) / fc) / (width_oct / 2.355)
    return g * np.exp(-0.5 * x * x)


def shelf(f, fc, g, high=False):
    x = np.log2(np.maximum(f, 1e-3) / fc) * 2.0
    s = 0.5 * (1 + np.tanh(x))
    return g * (s if high else 1 - s)


def mic_swap(f, mic):
    """Correcao SM57 -> microfone-alvo, limitada para nao realcar chiado."""
    c = curve_db(f, MICS[mic]) - curve_db(f, SM57)
    c = np.clip(c, -15, 9)
    c = np.where(f > 13000, np.minimum(c, 3), c)   # SM57 quase nao capta ali
    c = np.where(f < 90, np.minimum(c, 0), c)      # nao realcar grave/vento
    return c


def sax_clean(f):
    """Limpeza basica de sax alto com mic dinamico perto da campana."""
    return hp(f, 100, 2) + shelf(f, 200, -2) + bell(f, 300, -3, 1.2) + bell(f, 800, -2, 1.5)


# ---------------------------------------------------------------- presets
PRESETS = [
    # arquivo, nome no pedal (<=16 ASCII), descricao, curva(f) em dB, efeito
    # --- Microfones
    ("01_U87_Studio", "U87 Studio", "Neumann U87: neutro, brilho suave em 8-12 kHz",
     lambda f: sax_clean(f) + mic_swap(f, "U87"), None),
    ("02_R121_Fita", "R121 Fita", "Royer R-121 (fita): quente, agudos macios",
     lambda f: sax_clean(f) + mic_swap(f, "R121") + bell(f, 250, 1.5, 0.8), None),
    ("03_U47_Vintage", "U47 Vintage", "Neumann U47 (valvula): corpo nos medios-graves, classico",
     lambda f: sax_clean(f) + mic_swap(f, "U47") + bell(f, 400, 1, 0.8), None),
    ("04_MD421_Rock", "MD421 Rock", "Sennheiser MD421: medio com ataque, corta na banda",
     lambda f: sax_clean(f) + mic_swap(f, "MD421") + hp(f, 120, 2), None),
    ("05_RE20_Radio", "RE20 Radio", "Electro-Voice RE20: plano, grave controlado",
     lambda f: sax_clean(f) + mic_swap(f, "RE20"), None),
    ("06_C4038_Jazz", "Coles4038 Jazz", "Coles 4038 (fita BBC): escuro e aveludado",
     lambda f: sax_clean(f) + mic_swap(f, "C4038"), None),
    ("07_SM57_Natural", "SM57 Natural", "SM57 so com a EQ de sax (sem emulacao)",
     lambda f: sax_clean(f) + shelf(f, 200, -1) + bell(f, 2800, 1, 1.0)
     + bell(f, 5500, -3, 2.0) + shelf(f, 10000, 2, high=True), None),
    # --- Palco
    ("08_Sax_Ao_Vivo", "Sax Ao Vivo", "Palco: menos grave e menos agudo, reduz microfonia",
     lambda f: hp(f, 150, 3) + bell(f, 250, -4, 1.2) + bell(f, 800, -2, 1.5)
     + bell(f, 3000, 2, 1.0) + bell(f, 5500, -3, 2.0) + lp(f, 12000, 2), None),
    # --- Ambiente
    ("09_Sala_Curta", "U87 Sala Curta", "U87 + reflexoes iniciais de sala pequena (46 ms)",
     lambda f: sax_clean(f) + mic_swap(f, "U87"), "room"),
    # --- Saxofonistas (aproximacao de timbre, nao e o som deles): smooth, jazz, funk, rock
    ("10_Sanborn_Solo", "Sanborn Solo", "Inspirado em David Sanborn: U87 com presenca forte em 2.5 kHz",
     lambda f: sax_clean(f) + mic_swap(f, "U87") + hp(f, 130, 2) + bell(f, 2500, 4, 1.0), None),
    ("11_KennyG_Smooth", "Kenny G Smooth", "Inspirado em Kenny G: R-121, medios redondos, topo macio",
     lambda f: sax_clean(f) + mic_swap(f, "R121") + bell(f, 200, 2, 0.8)
     + bell(f, 1000, -1.5, 1.0) + lp(f, 11000, 2), None),
    ("12_Andre_Paganelli", "Andre Paganelli", "Inspirado em Andre Paganelli (smooth jazz/gospel): doce e cantado, corpo quente, brilho aveludado",
     lambda f: sax_clean(f) + mic_swap(f, "C414") + bell(f, 230, 1.5, 1.0) + bell(f, 1800, 1.5, 1.0)
     + bell(f, 4500, -2, 1.5) + bell(f, 9000, 1.5, 0.8) + lp(f, 15000, 2), None),
    ("13_Grover_Wash", "Grover Wash Jr", "Inspirado em Grover Washington Jr.: soul suave e encorpado",
     lambda f: sax_clean(f) + mic_swap(f, "U47") + bell(f, 250, 1.5, 1.0) + bell(f, 1200, 1, 1.0)
     + lp(f, 12000, 2), None),
    ("14_Desmond_Cool", "Desmond Cool", "Inspirado em Paul Desmond: Coles 4038, seco e aveludado",
     lambda f: sax_clean(f) + mic_swap(f, "C4038") + bell(f, 600, 1, 1.0)
     + bell(f, 3000, -1.5, 1.0), None),
    ("15_Cannonball", "Cannonball", "Inspirado em Cannonball Adderley: U47 encorpado e brilhante",
     lambda f: sax_clean(f) + mic_swap(f, "U47") + bell(f, 250, 1.5, 1.0)
     + bell(f, 4000, 2, 1.0), None),
    ("16_Coltrane", "Coltrane", "Inspirado em John Coltrane: escuro, denso, medios cheios",
     lambda f: sax_clean(f) + mic_swap(f, "U47") + bell(f, 600, 1.5, 0.9)
     + bell(f, 3000, -1, 1.0) + lp(f, 9000, 2), None),
    ("17_Phil_Woods", "Phil Woods", "Inspirado em Phil Woods: bebop claro e cortante",
     lambda f: sax_clean(f) + mic_swap(f, "C414") + bell(f, 2000, 2, 1.0) + bell(f, 500, -1, 1.0), None),
    ("18_Art_Pepper", "Art Pepper", "Inspirado em Art Pepper: west coast, quente e lirico",
     lambda f: sax_clean(f) + mic_swap(f, "R121") + bell(f, 350, 1, 1.0) + bell(f, 2500, 1, 1.0), None),
    ("19_Kenny_Garrett", "Kenny Garrett", "Inspirado em Kenny Garrett: moderno, intenso, com borda",
     lambda f: sax_clean(f) + mic_swap(f, "C414") + hp(f, 120, 2) + bell(f, 3200, 3, 1.2)
     + shelf(f, 9000, 1.5, high=True), None),
    ("20_Dulfer_Funk", "Dulfer Funk", "Inspirado em Candy Dulfer: MD421, ataque e presenca para funk",
     lambda f: sax_clean(f) + mic_swap(f, "MD421") + hp(f, 140, 2)
     + bell(f, 2200, 3, 1.2) + bell(f, 600, -1.5, 1.2), None),
    ("21_Maceo_Parker", "Maceo Parker", "Inspirado em Maceo Parker (James Brown): funk nasal e brilhante",
     lambda f: sax_clean(f) + mic_swap(f, "MD421") + hp(f, 160, 2) + bell(f, 1300, 3, 1.3)
     + bell(f, 3500, 2, 1.2), None),
    ("22_LeRoi_Moore", "LeRoi Moore", "Inspirado em LeRoi Moore (DMB): corpo e medio marcado, funk",
     lambda f: sax_clean(f) + mic_swap(f, "U87") + bell(f, 220, 1.5, 1.0)
     + bell(f, 1700, 2.5, 1.2) + bell(f, 5500, -1.5, 2.0), None),
    ("23_Jeff_Coffin", "Jeff Coffin", "Inspirado em Jeff Coffin (DMB): grande, moderno, com borda",
     lambda f: sax_clean(f) + mic_swap(f, "MD421") + hp(f, 110, 2)
     + bell(f, 3000, 2.5, 1.0) + shelf(f, 9000, 1.5, high=True), None),
    ("24_Big_Man_Rock", "Clemons Rock", "Inspirado em Clarence Clemons (E Street Band): grande e roqueiro",
     lambda f: sax_clean(f) + mic_swap(f, "MD421") + bell(f, 200, 2, 1.0) + bell(f, 2000, 3, 1.0)
     + bell(f, 5000, -1, 1.5), None),
    # --- Mesas, pres e fita (so a curva de EQ/cor tipica, sem saturacao)
    ("25_SSL_E_Sax", "SSL E Sax", "Canal SSL 4000 E: HPF 100, corte 300, HMF +3 dB 3 kHz, HF +2 dB 12 kHz",
     lambda f: mic_swap(f, "U87") + hp(f, 100, 3) + bell(f, 300, -3.5, 1.5)
     + bell(f, 3000, 3, 1.2) + shelf(f, 12000, 2, high=True) + bell(f, 800, -1.5, 1.5), None),
    ("26_SSL_G_Punch", "SSL G Punch", "Canal SSL G: corpo em 200 Hz, medio-agudo para frente, topo aberto",
     lambda f: mic_swap(f, "C414") + hp(f, 90, 3) + bell(f, 200, 1.5, 1.0)
     + bell(f, 450, -3, 1.8) + bell(f, 1800, 2.5, 1.2) + shelf(f, 10000, 1.5, high=True), None),
    ("27_Neve_1073", "Neve 1073", "Pre/EQ Neve 1073: medios-graves gordos, 1.6 kHz para frente, topo sedoso",
     lambda f: sax_clean(f) + mic_swap(f, "U87") + shelf(f, 220, 1.5) + bell(f, 1600, 2.5, 0.9)
     + shelf(f, 12000, 2, high=True) + lp(f, 18000, 1), None),
    ("28_API_550", "API 550 Punch", "EQ API 550: medio agressivo em 2.5 kHz, ataque firme",
     lambda f: sax_clean(f) + mic_swap(f, "MD421") + bell(f, 400, -2, 1.5) + bell(f, 2500, 3.5, 1.6)
     + bell(f, 7000, 1.5, 1.0), None),
    ("29_Helios_69", "Helios 69", "Console Helios (anos 60/70): medio-grave redondo, agudo vintage",
     lambda f: sax_clean(f) + mic_swap(f, "U47") + bell(f, 300, 1.5, 0.8) + bell(f, 1200, 1.5, 1.0)
     + bell(f, 10000, 2, 0.8) + lp(f, 14000, 2), None),
    ("30_Studer_Tape", "Studer A80 Tape", "Fita Studer A80: reforco de grave (head bump) e topo arredondado",
     lambda f: sax_clean(f) + mic_swap(f, "U87") + bell(f, 110, 2, 1.2) + bell(f, 60, -2, 1.5)
     + lp(f, 15000, 2) + bell(f, 4000, 0.5, 0.7), None),
    # --- FX
    ("31_Gopalnath_Raga", "Gopalnath Raga", "Inspirado em Kadri Gopalnath (sax carnatico): FX com vogal 'ah', ressonador tipo citara em Eb e swell ao contrario",
     lambda f: hp(f, 200, 3) + bell(f, 750, 6, 2.5) + bell(f, 1250, 5, 3.0)
     + bell(f, 2600, 4, 3.0) + bell(f, 450, -4, 1.5) + lp(f, 8000, 3), "psico"),
    ("32_LoFi_Radio", "LoFi Radio", "Efeito radio antigo",
     lambda f: hp(f, 400, 4) + lp(f, 4000, 6) + bell(f, 1500, 5, 1.0), None),
]


def min_phase(mag_lin):
    full = np.concatenate([mag_lin, mag_lin[-2:0:-1]])
    cep = np.fft.ifft(np.log(np.maximum(full, 1e-8))).real
    fold = np.zeros_like(cep)
    fold[0] = cep[0]
    fold[1:NFFT // 2] = 2 * cep[1:NFFT // 2]
    fold[NFFT // 2] = cep[NFFT // 2]
    return np.fft.ifft(np.exp(np.fft.fft(fold))).real


def add_room(h):
    """Reflexoes iniciais sinteticas (sala pequena), dentro dos 46 ms do pedal."""
    rng = np.random.default_rng(87)
    n = np.arange(TAPS)
    t = n / RATE
    tail = rng.standard_normal(TAPS) * np.exp(-t / 0.018)
    tail[: int(0.004 * RATE)] = 0.0                      # pre-delay 4 ms
    for d, g in ((0.0045, 0.35), (0.0071, 0.28), (0.0098, 0.22), (0.013, 0.18)):
        tail[int(d * RATE)] += g / 0.12                  # primeiras reflexoes discretas
    T = np.fft.rfft(tail, NFFT)
    f = np.fft.rfftfreq(NFFT, 1 / RATE)
    T *= 10 ** ((lp(f, 6000, 2) + hp(f, 200, 1)) / 20)   # paredes absorvem agudos
    tail = np.fft.irfft(T, NFFT)[:TAPS]
    tail *= np.sqrt(0.1 / np.sum(tail ** 2))             # energia -10 dB do som direto
    wet = np.convolve(h, tail)[:TAPS]
    return h + wet


def spread(h, iters=200, win_ms=6.0, decay_ms=4.0, seed=1):
    """Espalha a energia do IR em ~6 ms (fase aleatoria) mantendo a curva.

    O IR de fase minima concentra a energia em poucas amostras; com o pico limitado
    a 0 dBFS ele passa pouco sinal. Espalhado, o mesmo pico permite ~17 dB a mais,
    com a curva mudando no maximo ~1 dB (em 1/3 de oitava).
    """
    f = np.fft.rfftfreq(NFFT, 1 / RATE)
    H0 = np.fft.rfft(h, NFFT)
    mag = np.abs(H0)
    n = np.arange(TAPS)
    L = int(win_ms * 1e-3 * RATE)
    rng = np.random.default_rng(seed)
    x = np.fft.irfft(mag * np.exp(1j * (np.angle(H0) + rng.uniform(-np.pi, np.pi, len(f)) * (f > 80))), NFFT)
    env = np.where(n < L, 1, np.exp(-(n - L) / (decay_ms * 1e-3 * RATE)))
    for _ in range(iters):
        x[TAPS:] = 0
        x[:TAPS] *= env
        pk = np.percentile(np.abs(x[:TAPS]), 99.5)
        x[:TAPS] = np.clip(x[:TAPS], -pk, pk)
        x = np.fft.irfft(mag * np.exp(1j * np.angle(np.fft.rfft(x))), NFFT)
    return x[:TAPS].copy()


def add_psico(h):
    """Efeito do slot 31 (Gopalnath Raga): ressonador metalico afinado em Mi bemol + swell ao contrario.

    - Ressonador: pente com realimentacao a cada 6.43 ms (155.6 Hz = Eb3, a tonica do
      sax alto). Realca a serie harmonica de Eb e da um zumbido metalico, tipo sitar/robo.
    - Swell: ruido filtrado que cresce ate 42 ms e corta seco, como reverb ao contrario
      (cada nota ganha um "vuush" que sobe logo depois do ataque).
    Tudo cabe nos 46 ms do pedal. Nao ha modulacao: um IR e fixo, nao varre como phaser.
    """
    n = np.arange(TAPS)
    t = n / RATE
    f = np.fft.rfftfreq(NFFT, 1 / RATE)
    # ressonador afinado
    d = int(round(RATE / 155.56))
    comb = np.zeros(TAPS)
    for k in range(1, TAPS // d + 1):
        comb[k * d] = 0.82 ** k              # todos positivos: realca a serie de Eb
    wet_comb = np.convolve(h, comb)[:TAPS]
    # swell ao contrario
    rng = np.random.default_rng(16)
    sw = rng.standard_normal(TAPS)
    T = np.fft.rfft(sw, NFFT)
    T *= 10 ** ((hp(f, 600, 2) + lp(f, 7000, 3) + bell(f, 2400, 6, 1.5)) / 20)
    sw = np.fft.irfft(T, NFFT)[:TAPS]
    end = 0.042
    env = np.where(t < end, (t / end) ** 3, 0.0)
    sw *= env
    wet_sw = np.convolve(h, sw)[:TAPS]
    wet_sw *= np.sqrt(np.sum(h ** 2) * 2.0 / np.sum(wet_sw ** 2))   # ~+3 dB acima do som direto
    return h + 0.7 * wet_comb + wet_sw


def design(curve, room):
    f = np.fft.rfftfreq(NFFT, 1 / RATE)
    db = curve(f)
    h = min_phase(10 ** (db / 20))[:TAPS].copy()
    if room == "psico":
        h = add_psico(spread(h))
    else:
        h = spread(h)
    if room == "room":
        h = add_room(h)          # reflexoes depois do spread, para manter a sala
    fade = 256
    h[-fade:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, fade)))
    return h


def band_gain_db(h):
    f = np.fft.rfftfreq(NFFT, 1 / RATE)
    H = np.abs(np.fft.rfft(h, NFFT))
    m = (f >= 200) & (f <= 4000)
    return 10 * np.log10(np.mean(H[m] ** 2))


def main():
    OUT.mkdir(exist_ok=True)
    irs = []
    for key, name, desc, curve, room in PRESETS:
        h = design(curve, room)
        h *= 0.98 / np.abs(h).max()          # cada IR no maximo que o pico permite
        irs.append((key, name, desc, h))
    # todos no nivel do mais baixo, para os presets terem o mesmo volume
    target_db = min(band_gain_db(h) for *_, h in irs)
    f = np.fft.rfftfreq(8192, 1 / RATE)
    manifest = []
    for key, name, desc, h in irs:
        h = h * 10 ** ((target_db - band_gain_db(h)) / 20)
        assert len(name) <= 16 and name.isascii()
        path = OUT / f"{key}.wav"
        export_wav([int(round(v * 8388607)) for v in h], path)
        H = 20 * np.log10(np.abs(np.fft.rfft(h, 8192)) + 1e-12)
        pts = {hz: round(float(H[int(np.argmin(np.abs(f - hz)))]), 1)
               for hz in (100, 250, 1000, 3000, 6000, 10000, 15000)}
        manifest.append({"arquivo": path.name, "nome": name, "descricao": desc, "dB_por_Hz": pts})
        print(f"{path.name:22s} '{name}'  pico {np.abs(h).max():.2f}  {pts}")
    print(f"nivel comum 200 Hz-4 kHz: {target_db:+.1f} dB")
    (OUT / "presets.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
