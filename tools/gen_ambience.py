# -*- coding: utf-8 -*-
"""Camas de ambiente por lugar, hechas aquí: sin modelos ni grabaciones de terceros con condiciones.

Lluvia, viento, mar, zumbidos, relojes, campanas…: síntesis propia (MIT). Pasos, puertas, papel, madera y metal: Kenney RPG Audio
(CC0), ya en el juego. Murmullos: muchas voces del propio juego (Kokoro, Apache 2.0) superpuestas hasta no entenderse.
Todo es circular: el final enlaza con el principio sin corte.

  python tools/gen_ambience.py            las 46, en assets/ambient/ (WAV mono 22.050 Hz, 20 s)
  python tools/gen_ambience.py muelle     solo esa
Necesita numpy, scipy y ffmpeg.
"""
import glob, os, subprocess, sys, zlib
import numpy as np
from functools import lru_cache
from scipy.io import wavfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, SEG = 22050, 20
N = SR * SEG
T = np.arange(N) / SR
F = np.fft.rfftfreq(N, 1 / SR)
KENNEY = f"{RAIZ}/assets/audio/kenney_rpg-audio"
R = np.random.default_rng(1)


# --- piezas básicas (todas circulares) ---
def norm(x):
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-9)


def filtra(x, lo, hi):
    g = 1 / (1 + (lo / np.maximum(F, .01)) ** 4) / (1 + (F / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * g, N)


def ruido(lo, hi, caida=0.0):
    e = R.normal(size=len(F)) + 1j * R.normal(size=len(F))
    g = np.maximum(F, 20) ** -caida / (1 + (lo / np.maximum(F, .01)) ** 4) / (1 + (F / hi) ** 4)
    return norm(np.fft.irfft(e * g, N))


def vaiven(ciclos=5, suelo=.25):
    """Envolvente lenta y periódica entre suelo y 1."""
    x = sum(R.normal() / k ** .5 * np.sin(2 * np.pi * (k * T / SEG + R.random())) for k in range(1, ciclos + 1))
    x = (x - x.min()) / (np.ptp(x) + 1e-9)
    return suelo + (1 - suelo) * x


def pon(x, s, t, vol=1.0):
    i = (int(t * SR) + np.arange(len(s))) % N
    np.add.at(x, i, s * vol)


def eco(x, seg=1.5, mezcla=.5, brillo=3000):
    t = np.arange(int(min(seg * 1.5, SEG) * SR)) / SR
    h = np.zeros(N); h[:len(t)] = R.normal(size=len(t)) * np.exp(-6.9 * t / seg)
    h = filtra(h, 80, brillo); h /= np.sqrt(np.sum(h ** 2))
    return x * (1 - mezcla) + np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h), N) * mezcla


def tiempos(n, sep=.6):
    """n momentos irregulares, sin amontonarse."""
    p = SEG / n
    return [(k + .5 + (R.random() - .5) * sep) * p for k in range(n)]


def golpe(f, dur, caida=6.0, desliza=0.0):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * (f * t + desliza * t * t / 2)) * np.exp(-caida * t / dur) * np.minimum(1, t / .002)


@lru_cache(None)
def audio(ruta):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, "<f4").astype(float)
    return x / (np.abs(x).max() + 1e-9)


def junta(*golpes):
    s = np.zeros(max(map(len, golpes)))
    for g in golpes:
        s[:len(g)] += g
    return s


# --- capas ---
def lluvia(fina=.5):
    x = ruido(900, 8500, .35) * vaiven(4, .75) * .6 + ruido(200, 900, .3) * .2
    for t in R.random(int(900 * fina)) * SEG:
        pon(x, golpe(R.uniform(1200, 4500), R.uniform(.006, .02)), t, R.uniform(.2, 1.1))
    return norm(x)


def viento(grave=250, agudo=900):
    bandas = np.geomspace(grave, agudo, 5)
    return norm(ruido(50, grave, .6) * vaiven(4, .35) * .8 + sum(ruido(f * .85, f * 1.15) * vaiven(7, 0) ** 2 * .6 for f in bandas))


def olas(n=3):
    x = ruido(60, 400, .5) * .25
    for t in tiempos(n, .3):
        d = (T - t + SEG / 2) % SEG - SEG / 2
        sube = np.where(d < 0, np.exp(d / 1.1), np.exp(-d / 1.9))
        x += ruido(150, 1400, .4) * sube + ruido(1400, 6500, .3) * np.where(d < 0, np.exp(d / .5), np.exp(-d / 1.4)) * .55
    return norm(x)


def chapoteo():
    x = ruido(100, 500, .4) * .25
    for t in tiempos(16):
        d = (T - t + SEG / 2) % SEG - SEG / 2
        x += ruido(250, 1600, .4) * np.exp(-(d / R.uniform(.12, .3)) ** 2) * R.uniform(.3, 1)
    return norm(x)


def agua():
    x = ruido(500, 3500, .4) * .35
    for t in R.random(420) * SEG:
        pon(x, golpe(R.uniform(350, 1500), R.uniform(.03, .09), 5, R.uniform(1000, 6000)), t, R.uniform(.2, .9))
    return norm(x)


def zumbido(f=50, arm=(1, .6, .35, .2, .12), soplo=.3):
    return norm(sum(a * np.sin(2 * np.pi * (f * (k + 1) * T + R.random())) for k, a in enumerate(arm)) + ruido(80, 600, .5) * soplo)


def fluor():
    x = sum(np.sin(2 * np.pi * (100 * k * T + R.random())) / k ** .8 for k in range(1, 24)) * .3
    parp = np.ones(N)
    for t in tiempos(4):
        for j in range(4):
            i = (int((t + j * .07) * SR) + np.arange(int(.03 * SR))) % N
            parp[i] = .15
    return norm(filtra(x, 300, 4000) * parp)


def ventila():
    return norm(ruido(60, 900, .7) + .15 * zumbido(100))


def gotas(n=9, sala=1.8):
    x = np.zeros(N)
    for t in tiempos(n):
        pon(x, golpe(R.uniform(700, 1500), .12, 6, R.uniform(2000, 6000)), t, R.uniform(.5, 1))
    return eco(x, sala, .5)


def reloj(periodo=1.0, tono=2200):
    x = np.zeros(N)
    for k in range(int(SEG / periodo)):
        pon(x, junta(golpe(tono * (1 if k % 2 else .8), .03), .4 * golpe(tono * .31, .05)), k * periodo, 1)
    return eco(x, .4, .3)


def engranajes():
    x = np.zeros(N)
    for k in range(20):
        pon(x, junta(golpe(180 if k % 2 else 140, .25), .6 * golpe(950, .08), .4 * golpe(1730, .12)), k, 1)
        for j in range(4):
            pon(x, golpe(620 + 40 * j, .04), k + .25 * j, .2)
    return eco(x, 1.6, .4)


def campana(veces=(3, 8), f=196):
    x = np.zeros(N)
    for v in veces:
        for r, a, d in ((.5, .5, 7), (1, 1, 5), (1.19, .6, 4), (1.5, .4, 3.4), (2, .5, 2.6), (2.74, .25, 1.6), (3.76, .15, 1)):
            pon(x, golpe(f * r, d, 5), v, a)
    return eco(x, 2.5, .4, 2000)


def grillos():
    x = np.zeros(N)
    for f, per in ((4200, .8), (4650, 1.0), (3900, 1.25)):
        fase = R.random()
        for k in range(int(SEG / per)):
            for j in range(3):
                t = np.arange(int(.022 * SR)) / SR
                pon(x, np.sin(2 * np.pi * f * t) * np.hanning(len(t)), (k + fase) * per + j * .035, R.uniform(.5, 1))
    return eco(x, .6, .3, 8000)


def trafico(coches=4):
    x = ruido(40, 350, .6) * .8
    for t in tiempos(coches) if coches else []:
        d = (T - t + SEG / 2) % SEG - SEG / 2
        x += ruido(120, 1500, .5) * np.exp(-(d / R.uniform(.8, 1.6)) ** 2) * R.uniform(.5, 1.2)
    return norm(x)


def sirena():
    d = (T - 11) / 3.5
    fase = 2 * np.pi * np.cumsum(620 + 130 * np.sin(2 * np.pi * .4 * T)) / SR
    return eco(filtra(np.sin(fase) + .3 * np.sin(2 * fase), 300, 1500) * np.exp(-d ** 2), 2.5, .7, 1500)


def bocina(f=98, t0=6, dur=2.2):
    t = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * k * (1 + .002 * (k % 2)) * t) / k for k in range(1, 9)) * np.minimum(1, t / .25) * np.minimum(1, (dur - t) / .5)
    x = np.zeros(N); pon(x, s, t0)
    return eco(filtra(x, 60, 900), 3, .6, 900)


def gaviotas(n=3):
    x = np.zeros(N)
    for t0 in tiempos(n):
        base = R.uniform(1250, 1600)
        for j in range(R.integers(2, 5)):
            d = R.uniform(.22, .36); t = np.arange(int(d * SR)) / SR / d
            f = base * (1 + .45 * np.sin(np.pi * np.minimum(t * 1.6, 1)) - .25 * t) * (1 + .015 * np.sin(2 * np.pi * 38 * t * d))
            fase = 2 * np.pi * np.cumsum(f) / SR
            pon(x, (np.sin(fase) + .5 * np.sin(2 * fase) + .25 * np.sin(3 * fase)) * np.sin(np.pi * t) ** .6, t0 + j * (d + .09), 1 - j * .15)
    return eco(x, 1.8, .55, 5000)


def graznido(n=2):
    x = np.zeros(N)
    for t0 in tiempos(n):
        for j in range(3):
            t = np.arange(int(.28 * SR)) / SR
            fase = 2 * np.pi * np.cumsum(480 - 250 * t) / SR
            pon(x, np.tanh(3 * sum(np.sin(k * fase) / k ** .3 for k in range(1, 9))) * np.hanning(len(t)) * (1 + .4 * R.normal(size=len(t))), t0 + j * .45)
    return eco(filtra(x, 700, 2600), 2.5, .6)


def perro(n=2):
    x = np.zeros(N)
    for t0 in tiempos(n):
        for j in range(R.integers(2, 4)):
            t = np.arange(int(.17 * SR)) / SR
            fase = 2 * np.pi * np.cumsum(330 + 260 * np.exp(-((t - .05) / .04) ** 2)) / SR
            pon(x, (sum(np.sin(k * fase) / k ** .6 for k in range(1, 8)) + .8 * R.normal(size=len(t))) * np.exp(-t / .05) * np.minimum(1, t / .008), t0 + j * .42)
    return eco(filtra(x, 350, 1600), 1.8, .65, 1600)


def fuego():
    x = ruido(40, 300, .6) * .5 + ruido(500, 3000, .5) * vaiven(8, .2) * .2
    for t in R.random(260) * SEG:
        d = R.uniform(.003, .02)
        pon(x, R.normal(size=int(d * SR)) * np.linspace(1, 0, int(d * SR)) ** 2, t, R.exponential(1.1))
    return norm(x)


def pitidos(f=980, cada=1.0, dur=.09):
    x = np.zeros(N); t = np.arange(int(dur * SR)) / SR
    for k in range(int(SEG / cada)):
        pon(x, np.sin(2 * np.pi * f * t) * np.hanning(len(t)) ** .3, k * cada)
    return eco(x, .9, .4)


def telefono(t0=(5, 7.5)):
    x = np.zeros(N); t = np.arange(int(1.1 * SR)) / SR
    for v in t0:
        pon(x, (np.sin(2 * np.pi * 1050 * t) + .7 * np.sin(2 * np.pi * 1320 * t)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 20 * t))) * np.minimum(1, (1.1 - t) / .1), v)
    return eco(filtra(x, 500, 3000), .8, .6, 2200)


def teclas(n=70, maquina=False):
    x = np.zeros(N)
    for rafaga in tiempos(6):
        for j in range(n // 6):
            d = .05 if maquina else .02
            pon(x, R.normal(size=int(d * SR)) * np.exp(-np.arange(int(d * SR)) / SR / (d / 5)) + golpe(R.uniform(1500, 2600), d) * .6, rafaga + j * R.uniform(.1, .17), R.uniform(.4, 1))
    return eco(filtra(x, 500, 7000), .5, .35)


def moscas():
    x = np.zeros(N)
    for t0 in tiempos(3):
        d = R.uniform(1.5, 3); t = np.arange(int(d * SR)) / SR
        fase = 2 * np.pi * np.cumsum(185 + 22 * np.sin(2 * np.pi * 1.3 * t + R.random()) + 9 * np.sin(2 * np.pi * 5 * t)) / SR
        pon(x, sum(np.sin(k * fase) / k ** .7 for k in range(1, 10)) * np.sin(np.pi * t / d) ** 2, t0)
    return norm(x)


def motor():
    return norm(zumbido(38, (1, .8, .5, .35, .25, .15), .5) * vaiven(3, .8) + ruido(60, 900, .7) * .8)


def limpias():
    x = np.zeros(N)
    for k in range(16):
        d = .5; t = np.arange(int(d * SR)) / SR
        pon(x, R.normal(size=len(t)) * np.sin(np.pi * t / d) ** 2 * (.6 if k % 2 else 1), k * 1.25, 1)
        pon(x, golpe(120, .08), k * 1.25 + .5, 2)
    return norm(filtra(x, 100, 1400))


def burbujas():
    x = np.zeros(N)
    for t in R.random(110) * SEG:
        pon(x, golpe(R.uniform(250, 800), R.uniform(.04, .09), 4, R.uniform(1500, 5000)), t, R.uniform(.3, 1))
    return eco(x, .5, .3)


def respirador():
    x = np.zeros(N)
    for k in range(5):
        for t0, lo, hi in ((0, 400, 2500), (1.7, 250, 1400)):
            d = (T - 4 * k - t0 - .7 + SEG / 2) % SEG - SEG / 2
            x += ruido(lo, hi, .3) * np.exp(-(d / .42) ** 2)
    return norm(x)


def aspersor():
    x = np.zeros(N)
    for k in range(80):
        d = .07; t = np.arange(int(d * SR)) / SR
        pon(x, R.normal(size=len(t)) * np.exp(-t / .02), k * .25, .6 + .4 * np.sin(2 * np.pi * k / 40))
    return norm(filtra(x, 1800, 8000))


def cencerros():
    x = np.zeros(N)
    for t in tiempos(13, 1.2):
        f = R.choice([610, 690, 780])
        pon(x, junta(golpe(f, .5), .6 * golpe(f * 1.53, .35), .4 * golpe(f * 2.4, .2)), t, R.uniform(.3, 1))
    return eco(x, 2, .6)


def timbre():
    x = np.zeros(N)
    for j, f in enumerate((1760, 1480)):
        pon(x, junta(golpe(f, 1.2), .4 * golpe(f * 2.76, .5)), 4 + j * .35)
    return eco(x, .7, .3)


def foley(patron, n, sala=.8, mezcla=.35, lo=60, hi=9000, pasos=False):
    """Efectos de Kenney (CC0) repartidos; pasos=True los encadena como alguien que camina."""
    fs = sorted(glob.glob(f"{KENNEY}/{patron}.ogg"))
    assert fs, patron
    x = np.zeros(N)
    if pasos:
        for t0 in tiempos(n):
            for j in range(7):
                pon(x, audio(fs[R.integers(len(fs))]), t0 + j * .58, .35 + .65 * np.sin(np.pi * (j + .5) / 7))
    else:
        for t in tiempos(n):
            pon(x, audio(fs[R.integers(len(fs))]), t, R.uniform(.5, 1))
    return eco(filtra(x, lo, hi), sala, mezcla)


@lru_cache(None)
def _voces():
    fs = sorted(glob.glob(f"{RAIZ}/assets/voz/**/*.ogg", recursive=True) + glob.glob(f"{RAIZ}/assets/voz/**/*.wav", recursive=True))
    assert len(fs) > 100, "faltan las voces en assets/voz"
    return fs


def murmullo(gente=18, sala=1.2, hi=1500):
    x = np.zeros(N)
    for _ in range(gente * 4):
        fs = _voces(); s = audio(fs[R.integers(len(fs))])[:6 * SR]
        pon(x, s * np.minimum(1, np.minimum(np.arange(len(s)), len(s) - np.arange(len(s))) / 800), R.random() * SEG, R.uniform(.5, 1))
    return norm(eco(filtra(x, 180, hi), sala, .6, hi))


# --- lugares: capa y nivel; los sucesos sueltos van a su pico, las camas a su media ---
SUENA = {
    "comisaria": lambda: [(fluor(), .05), (murmullo(6), .3), (teclas(), .25), (telefono(), .12), (foley("footstep0*", 2, pasos=True), .4)],
    "archivo_policial": lambda: [(fluor(), .12), (foley("bookFlip*", 5), .5), (foley("metalLatch", 3, 1.5), .4), (gotas(4), .2)],
    "puesto_policia": lambda: [(ventila(), .5), (moscas(), .12), (foley("creak*", 3), .35), (trafico(1), .2)],
    "oficina_corporativa": lambda: [(ventila(), .7), (teclas(90), .25), (murmullo(6, 1, 700), .15), (foley("footstep0*", 1, hi=900, pasos=True), .3)],
    "sala_consejo": lambda: [(ventila(), .35), (reloj(), .25), (foley("creak*", 2), .25), (foley("bookFlip*", 3), .3)],
    "despacho": lambda: [(trafico(2), .2), (reloj(), .3), (foley("creak*", 2), .25), (foley("bookFlip*", 2), .3)],
    "redaccion": lambda: [(murmullo(16), .6), (teclas(160, True), .5), (telefono((3, 5.4, 14)), .15), (foley("bookFlip*", 4), .3)],
    "hospital": lambda: [(ventila(), .5), (pitidos(), .12), (foley("footstep0*", 2, 2, .5, pasos=True), .45), (foley("doorClose_*", 1, 2, .6), .3)],
    "morgue": lambda: [(zumbido(50), .6), (ventila(), .3), (gotas(6, 2.5), .4)],
    "clinica": lambda: [(fluor(), .15), (viento(), .35), (gotas(7), .35)],
    "laboratorio": lambda: [(ventila(), .6), (zumbido(60), .2), (burbujas(), .3), (pitidos(1400, 5, .07), .08)],
    "sala_ensayos": lambda: [(zumbido(50), .25), (respirador(), .45), (pitidos(880, 1.25), .1)],
    "sanatorio": lambda: [(eco(viento(300, 1100), 3, .5), .8), (foley("creak*", 4, 2.5, .6), .5), (foley("doorClose_*", 2, 3, .7), .35)],
    "casa_barrio": lambda: [(zumbido(50), .15), (reloj(), .35), (trafico(2), .18), (foley("creak*", 2), .25)],
    "piso_modesto": lambda: [(zumbido(50), .3), (gotas(10, .4), .35), (trafico(3), .25), (murmullo(3, .6, 450), .12)],
    "iglesia_int": lambda: [(eco(viento(150, 500), 4, .7), .35), (gotas(4, 4.5), .3), (foley("creak*", 3, 4.5, .7), .5)],
    "capilla": lambda: [(eco(viento(100, 300), 3, .7), .2), (gotas(5, 3), .35), (fuego(), .12)],
    "tienda": lambda: [(zumbido(50), .45), (trafico(2), .2), (timbre(), .12), (murmullo(3, .5, 900), .12)],
    "bar": lambda: [(murmullo(22, 1, 2600), .9), (foley("metalPot*", 3), .2), (foley("../kenney_interface-sounds/glass_00*", 9), .3), (foley("footstep0*", 1, pasos=True), .25)],
    "trastienda": lambda: [(fluor(), .12), (zumbido(50), .15), (foley("bookPlace*", 4), .5), (foley("cloth[1-4]", 3), .4)],
    "salon_subasta": lambda: [(murmullo(14, 1.8, 1100), .55), (foley("cloth[1-4]", 4, 1.2), .3), (foley("chop", 2, 1.8, .5), .35)],
    "balneario": lambda: [(agua(), .6), (ventila(), .25), (gotas(6, 3), .3)],
    "tienda_dealer": lambda: [(zumbido(50), .45), (moscas(), .15), (trafico(2), .2), (murmullo(2, .5, 500), .15)],
    "sotano": lambda: [(eco(viento(70, 180), 3, .6), .2), (gotas(12, 3.5), .5), (foley("metalClick", 3, 3, .7), .3)],
    "almacen": lambda: [(eco(viento(120, 500), 4, .6), .4), (gotas(4, 4), .3), (foley("metalPot*", 3, 4.5, .8), .35), (foley("footstep0*", 1, 4, .7, pasos=True), .4)],
    "chatarreria": lambda: [(viento(), .6), (foley("metalPot*", 4, 1.5, .5), .4), (perro(), .15)],
    "torre": lambda: [(engranajes(), .6), (viento(300, 1200), .6), (foley("creak*", 3), .35)],
    "cabana_ermitano": lambda: [(fuego(), .6), (viento(200, 700), .45), (foley("creak*", 3), .35)],
    "local_voluntario": lambda: [(fluor(), .08), (murmullo(6, 2.2, 800), .25), (foley("footstep0*", 2, 2.2, .5, pasos=True), .45), (foley("bookPlace*", 2, 2), .35)],
    "archivo_medico": lambda: [(fluor(), .14), (ventila(), .25), (foley("bookFlip*", 5), .5), (foley("bookPlace*", 2, 1.4), .4)],
    "plaza_barrio": lambda: [(lluvia(.3), .25), (agua(), .25), (trafico(2), .25), (perro(1), .1), (foley("footstep0*", 1, 1.2, .5, pasos=True), .35)],
    "iglesia_ext": lambda: [(lluvia(1), .8), (viento(), .4), (campana(), .45)],
    "callejon": lambda: [(lluvia(.3), .3), (gotas(12, 1.2), .4), (trafico(2), .25), (foley("footstep0*", 1, 1.5, .5, pasos=True), .45)],
    "muelle": lambda: [(chapoteo(), .7), (viento(), .3), (foley("creak*", 4), .4), (bocina(), .15), (gaviotas(1), .2)],
    "azotea": lambda: [(viento(300, 1300), .9), (trafico(0), .35), (sirena(), .2)],
    "barrio_alto": lambda: [(grillos(), .18), (aspersor(), .05), (trafico(1), .25)],
    "costa": lambda: [(olas(), .9), (viento(), .25), (gaviotas(), .4), (campana((9,), 420), .05)],
    "montana": lambda: [(viento(350, 1100), .6), (agua(), .2), (cencerros(), .4), (graznido(1), .2)],
    "ciudad2": lambda: [(trafico(7), .8), (murmullo(10, 1, 900), .25), (bocina(330, 4, .5), .06), (bocina(392, 13, .35), .05), (sirena(), .15)],
    "ruta_clara": lambda: [(motor(), .8), (lluvia(.5), .35), (limpias(), .6)],
    "mapa_barrio": lambda: [(lluvia(.5), .5), (trafico(2), .35)],
    "mapa_centro": lambda: [(trafico(4), .6), (viento(), .2), (sirena(), .12)],
    "mapa_costa": lambda: [(olas(), .6), (viento(), .25), (gaviotas(2), .22)],
    "mapa_montana": lambda: [(viento(300, 1000), .6), (graznido(1), .15)],
    "mapa_ciudad2": lambda: [(trafico(6), .65), (murmullo(10, 1.5, 700), .15), (sirena(), .12)],
    "tablero_pistas": lambda: [(reloj(), .15), (ventila(), .25), (foley("bookFlip*", 4), .35), (foley("cloth[1-4]", 2), .25)],
}


FUERA = {"bar", "redaccion", "plaza_barrio", "iglesia_ext", "callejon", "muelle", "azotea", "costa", "montana", "ciudad2", "ruta_clara", "torre",
         "chatarreria", "mapa_barrio", "mapa_centro", "mapa_costa", "mapa_montana", "mapa_ciudad2"}


def crea(nombre):
    global R
    R = np.random.default_rng(zlib.crc32(nombre.encode()))
    x = np.zeros(N)
    for capa, nivel in SUENA[nombre]():
        cresta = np.abs(capa).max() / (np.sqrt(np.mean(capa ** 2)) + 1e-9)
        x += nivel * (capa / np.abs(capa).max() * 2.2 if cresta > 9 else norm(capa) * .5)
    x = filtra(x, 35, 10000)
    x = norm(x) * 10 ** ((-29 if nombre in FUERA else -33) / 20)      # cama discreta bajo la música; fuera suena algo más
    return np.tanh(x / .8) * .8


if __name__ == "__main__":
    salida = os.environ.get("SALIDA", f"{RAIZ}/assets/ambient")
    os.makedirs(salida, exist_ok=True)
    for nombre in sys.argv[1:] or SUENA:
        x = crea(nombre)
        wavfile.write(f"{salida}/{nombre}.wav", SR, (x * 32767).astype(np.int16))
        print(nombre, f"media {20 * np.log10(np.sqrt(np.mean(x ** 2))):.1f} dB  pico {20 * np.log10(np.abs(x).max()):.1f} dB", flush=True)
