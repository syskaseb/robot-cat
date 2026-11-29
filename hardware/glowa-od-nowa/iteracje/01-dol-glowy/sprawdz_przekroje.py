"""Read the four registered frontal widths from the two bed-oriented prints."""
import csv
import json
from pathlib import Path

import numpy as np
import trimesh

folder = Path(__file__).resolve().parent
baseline = folder.parents[2] / 'pomiary-proporcji-glowy' / 'dol-glowy-wg-czesci.csv'
bed = folder / 'STL'
orientations = json.loads((bed / 'orientacje.json').read_text(encoding='utf8'))
stations = json.loads((folder / 'walidacja.json').read_text(encoding='utf8'))['obrys']
triangles = []
for name in ('Maska', 'Potylica'):
    t = np.asarray(orientations[name]['macierz_na_stol'])
    mesh = trimesh.load_mesh(bed / (name + '.stl'), process=False)
    triangles.append((mesh.triangles - t[:, 3]) @ t[:, :3])
tri = np.concatenate(triangles)
eye_span = 218 * 260 / 740  # observed centres at the calibrated front camera
with baseline.open(encoding='utf-8-sig') as source:
    for row in csv.DictReader(source, delimiter=';'):
        v = int(row['wiersz'])
        if v not in (53, 54, 55, 56):
            continue
        z = float(row['z_mm'])
        cut = tri[(tri[:, :, 2].min(1) <= z) & (tri[:, :, 2].max(1) > z)]
        intersections = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            a, b = cut[:, i], cut[:, j]
            crossing = (a[:, 2] > z) != (b[:, 2] > z)
            a, b = a[crossing], b[crossing]
            t = (z - a[:, 2]) / (b[:, 2] - a[:, 2])
            intersections.extend(a[:, 1] + t * (b[:, 1] - a[:, 1]))
        width = np.ptp(intersections) / eye_span
        if abs(width - stations[v - 53]['nowa_E']) > .00006:
            raise ValueError((v, width))
        print(f'{v}: {width:.4f} E')
