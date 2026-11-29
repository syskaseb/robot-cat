"""Reuse the I11 native mask writer and per-facet finish with the released I11 as donor."""
from pathlib import Path
import sys
import zapis
zapis.PIN='e2d74a9c846f309f9ee929c11fdc756d64084911829cadc067e985476077a26b'
zapis.save(*map(Path,sys.argv[1:4]))
