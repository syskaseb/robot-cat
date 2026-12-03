from pathlib import Path
import sys
import podzial
from owale_przodu import corrected
from podparcie_owalu import run as support

def build(source,geometry,native):
    podzial.run(source,geometry,native,corrected)
    support(geometry)

if __name__=='__main__':build(*map(Path,sys.argv[1:4]))
