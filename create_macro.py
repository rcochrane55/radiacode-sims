import numpy as np
import csv
from pathlib import Path

output_dir = Path(__file__).resolve().parent

#detector geometry parameters

radiacode_model = "RC103"

if radiacode_model == "RC103":
    crystal_width = 10.0 #mm
    crystal_height = 10.0 #mm
    crystal_depth = 10.0 #mm

    sipm_side = 6.0
    sipm_thickness = 0.3
    sipm_package_side = 7.0
    sipm_face_offset = 0.5

    reflector_thickness = 0.4

if radiacode_model == "RC110":
    crystal_width = 14.0 #mm
    crystal_height = 14.0 #mm
    crystal_depth = 14.0 #mm

    sipm_side = 6.0
    sipm_thickness = 0.3
    sipm_package_side = 7.0
    sipm_face_offset = 0.5

    reflector_thickness = 0.4

if radiacode_model == "RC102":
    crystal_width = 10.0 #mm
    crystal_height = 10.0 #mm
    crystal_depth = 10.0 #mm

    sipm_side = 3.0
    sipm_thickness = 0.3
    sipm_package_side = 4.0
    sipm_face_offset = 0.5

    reflector_thickness = 0.4

crystal_position = (0.0, 0.0, 0.0) #mm

#optical map config

grid_points = 20
n_photons = 50000

surface_margin = 0.001 #mm

x_coords = np.linspace(-crystal_width/2 + surface_margin, crystal_width/2 - surface_margin, grid_points)
y_coords = np.linspace(-crystal_height/2 + surface_margin, crystal_height/2 - surface_margin, grid_points)
z_coords = np.linspace(-crystal_depth/2 + surface_margin, crystal_depth/2 - surface_margin, grid_points)

csv_headers = ["run_id", "x_mm", "y_mm", "z_mm"]

rows = []

with open(output_dir / "generate_map.mac", "w") as f:
    #detector geometry
    f.write("#detector geometry\n")

    f.write(f"/detector/crystalDimensions "
            f"{crystal_width} {crystal_height} {crystal_depth} mm\n")

    f.write(f"/detector/crystalPosition "
            f"{crystal_position[0]} {crystal_position[1]} {crystal_position[2]} mm\n")

    f.write(f"/detector/siPMSide {sipm_side} mm\n")
    f.write(f"/detector/siPMThickness {sipm_thickness} mm\n")
    f.write(f"/detector/siPMPackageSide {sipm_package_side} mm\n")
    f.write(f"/detector/siPMFaceOffset {sipm_face_offset} mm\n")
    f.write(f"/detector/reflectorThickness {reflector_thickness} mm\n\n")

    f.write("/run/numberOfThreads 16\n")
    f.write("/run/verbose 2\n")
    f.write("/run/initialize\n\n")
    f.write("/gps/particle opticalphoton\n\n")

    f.write("/gps/pos/type Point\n")
    f.write("/gps/ang/type iso\n")
    f.write("/gps/polarization 0 0 0\n\n")

    f.write("/gps/ene/type Arb\n")
    f.write("/gps/ene/emspec true\n")
    f.write("/gps/ene/diffspec true\n")
    f.write("/gps/hist/type arb\n")
    f.write("/gps/hist/file emission_gps.dat\n")
    f.write("/gps/hist/inter Lin\n\n")

    #generate optical map

    run_id = 0
    for x in x_coords:
        for y in y_coords:
            for z in z_coords:
                f.write(f"/gps/pos/centre "
                f"{x} {y} {z} mm\n")
                f.write(f"/run/beamOn {n_photons}\n")
                data = [run_id, x, y, z]
                rows.append(data)
                run_id += 1

with open(output_dir / "map_coords.csv", "w", newline="") as coords:
    writer = csv.writer(coords)
    writer.writerow(csv_headers)
    for i in range(len(rows)):
        writer.writerow(rows[i])