#!/usr/bin/env python3
"""Simulacion de la neurona LIF de la guia NEU (firmware/manual/NEU_projects/GUIA.md).

Usa la misma aritmetica entera que se propone para el CH32V203: en cada tic
(1 ms), primero la fuga u -= u >> k, despues se suman la corriente I y w por
cada spike recibido, y por ultimo se compara con el umbral (spike y u = 0).

De aqui salen los valores de "Que deberias ver" de las etapas 3, 5 y 6.
Uso: python3 sim_lif.py
"""
import bisect
import heapq
import math


def isi_corriente(I, k=4, umbral=1000, tics=3000):
    """Etapa 3a: corriente constante I. Devuelve el ISI en tics (None si no dispara)."""
    u, spikes = 0, []
    for n in range(1, tics + 1):
        u = u - (u >> k) + I
        if u >= umbral:
            spikes.append(n)
            u = 0
    if len(spikes) < 3:
        return None
    return spikes[-1] - spikes[-2]


def entradas_por_salida(w, M, k=4, umbral=1000, tics=4000):
    """Etapas 3b y 5: un spike de entrada de peso w cada M tics, sin corriente.
    Devuelve cuantos spikes de entrada hacen falta por cada spike de salida."""
    u, entradas, salidas = 0, 0, []
    for n in range(1, tics + 1):
        u = u - (u >> k)
        if n % M == 0:
            u += w
            entradas += 1
        if u >= umbral:
            salidas.append(entradas)
            u = 0
    if len(salidas) < 3:
        return None
    return salidas[-1] - salidas[-2]


def fase_acopladas(w, tic_A=1.000, tic_B=1.005, I=200, k=6, umbral=10000,
                   duracion=60000.0):
    """Etapa 6: dos neuronas con su propio tic (relojes distintos), acopladas
    en los dos sentidos con peso w. El spike llega al instante y se suma en el
    tic siguiente del receptor. Devuelve el rango de la fase de B respecto de
    A (0 = disparan juntas) en los ultimos 20 s."""
    u = {'A': 0, 'B': 0}
    tic = {'A': tic_A, 'B': tic_B}
    pendientes = {'A': 0, 'B': 0}
    spikes = {'A': [], 'B': []}
    eventos = [(tic_A, 'A'), (tic_B, 'B')]
    while eventos:
        t, n = heapq.heappop(eventos)
        if t > duracion:
            break
        u[n] = u[n] - (u[n] >> k) + I + w * pendientes[n]
        pendientes[n] = 0
        if u[n] >= umbral:
            u[n] = 0
            spikes[n].append(t)
            pendientes['B' if n == 'A' else 'A'] += 1
        heapq.heappush(eventos, (t + tic[n], n))
    A, fases = spikes['A'], []
    for tb in spikes['B']:
        i = bisect.bisect_right(A, tb) - 1
        if tb < duracion - 20000 or i < 0 or i + 1 >= len(A):
            continue
        fases.append((tb - A[i]) / (A[i + 1] - A[i]))
    return min(fases), max(fases)


if __name__ == '__main__':
    print("Etapa 3a: k = 4 (tau = %.1f tics), umbral 1000" % (-1 / math.log(1 - 1 / 16)))
    for I in (60, 62, 63, 64, 70, 100, 200, 400):
        print("  I = %3d -> ISI = %s tics" % (I, isi_corriente(I)))
    print("Etapa 3b: w = 300, una entrada cada M tics")
    for M in (2, 3, 4, 5, 6, 8):
        print("  M = %d -> %s entradas por spike de salida" % (M, entradas_por_salida(300, M)))
    print("Etapa 5: A dispara cada 16 tics (I = 100), B con peso w")
    for w in (600, 620, 640, 650, 660, 700, 800, 1000):
        print("  w = %4d -> %s spikes de A por spike de B" % (w, entradas_por_salida(w, 16)))
    print("Etapa 6: k = 6, umbral 10000, I = 200 (ISI de %s tics), relojes 0,5 %% distintos"
          % isi_corriente(200, k=6, umbral=10000))
    for w in (0, 100, 300, 1000):
        fmin, fmax = fase_acopladas(w)
        print("  w = %4d -> fase de B entre %.3f y %.3f" % (w, fmin, fmax))
