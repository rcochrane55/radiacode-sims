import pandas as pd
from pathlib import Path

gamma_lines = pd.read_csv("CRM_gamma_lines.csv")

macro_path = Path("run_RC110_CRM.mac")

with macro_path.open("w") as macro:
    macro.write("""
/control/verbose 1
/run/verbose 1

/control/execute RC110_customMarinelli.mac
/run/numberOfThreads 16
/run/initialize

/gps/particle gamma
/gps/ang/type iso

/gps/pos/type Volume
/gps/pos/shape Sphere
/gps/pos/radius 70 mm
/gps/pos/centre 0 -9.5 -16.70 mm
/gps/pos/confine marinelli
    """)
    for row in gamma_lines.itertuples():
        nuclide = row.nuclide
        energy = row.energy_keV
        events = int(row.events)

        filename = f"RC110_{nuclide}_{energy:.1f}.root"

        macro.write(f"# {nuclide} {energy:.1f} keV\n")

        macro.write(f"/gps/energy {energy} keV\n")
        macro.write(f"/analysis/setFileName {filename}\n")
        macro.write(f"/run/beamOn {events}\n")

print(f"Generated {macro_path}")