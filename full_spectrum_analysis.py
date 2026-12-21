import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import uproot
import awkward as ak

from pathlib import Path

from scipy.interpolate import RegularGridInterpolator

root_dir = Path(r"D:\Geant4\radiacode-sims-build")

gamma_file = Path("CRM_gamma_lines.csv")

gamma_lines = pd.read_csv(gamma_file)

optical_map = pd.read_csv("optical_response_map_RC110.csv")

x_grid = np.sort(optical_map["x_mm"].unique())
y_grid = np.sort(optical_map["y_mm"].unique())
z_grid = np.sort(optical_map["z_mm"].unique())

print(f"X grid: {len(x_grid)} points, {x_grid.min()} to {x_grid.max()} mm")
print(f"Y grid: {len(y_grid)} points, {y_grid.min()} to {y_grid.max()} mm")
print(f"Z grid: {len(z_grid)} points, {z_grid.min()} to {z_grid.max()} mm")

print(f"Expected grid points: {len(x_grid) * len(y_grid) * len(z_grid):,}")
print(f"Actual grid points: {len(optical_map):,}")

print(f"Minimum efficiency: {optical_map['efficiency'].min():.6f}")
print(f"Maximum efficiency: {optical_map['efficiency'].max():.6f}")
print(f"Mean efficiency: {optical_map['efficiency'].mean():.6f}")

optical_map = optical_map.sort_values(["x_mm", "y_mm", "z_mm"])

assert not optical_map.duplicated(
    ["x_mm", "y_mm", "z_mm"]
).any()

assert len(optical_map) == (
    len(x_grid) * len(y_grid) * len(z_grid)
)

efficiency_grid = optical_map["efficiency"].to_numpy().reshape(len(x_grid), len(y_grid), len(z_grid))

optical_interpolator = RegularGridInterpolator((x_grid, y_grid, z_grid), efficiency_grid, method="linear", bounds_error=True)

center_efficiency = optical_interpolator([[0, 0, 0]])[0]

print(f"Crystal center efficiency: {center_efficiency:.6f}")

eta_ref = optical_interpolator(
    [[0.0, 6.999, 0.5]]
)[0]

print(f"Reference efficiency: {eta_ref:.6f}")

def optical_correction(sim, interpolator):
    # keep number of steps per event
    step_counts = ak.num(sim["step_energy"], axis=1)

    x = ak.to_numpy(ak.flatten(sim["step_x"]))
    y = ak.to_numpy(ak.flatten(sim["step_y"]))
    z = ak.to_numpy(ak.flatten(sim["step_z"]))

    positions = np.column_stack((x, y, z))

    # Clip coordinates to optical map boundaries
    positions = np.clip(positions, [x_grid.min(), y_grid.min(), z_grid.min()], [x_grid.max(), y_grid.max(), z_grid.max()])

    efficiencies = interpolator(positions)

    efficiencies = ak.unflatten(efficiencies, step_counts)

    weighted_steps = sim["step_energy"] * efficiencies

    weighted_energy = ak.sum(weighted_steps, axis=1)

    return ak.to_numpy(weighted_energy)

print(gamma_lines)

gamma_lines["filepath"] = [root_dir / f"RC110_{row.nuclide}_{row.energy_keV:.1f}.root" 
                           for row in gamma_lines.itertuples()]

gamma_lines["exists"] = gamma_lines["filepath"].apply(lambda path: path.is_file())

missing = gamma_lines[~gamma_lines["exists"]]

if not missing.empty:
    print("Missing ROOT files:")
    print(missing[["nuclide", "energy_keV", "filepath"]])
    print(missing["filepath"].to_string(index=False))

    raise FileNotFoundError(f"{len(missing)} ROOT files are missing.")

print(f"Found all {len(gamma_lines)} ROOT files.")

test_row = gamma_lines[gamma_lines["nuclide"] == "Cs137"].iloc[0]

with uproot.open(test_row["filepath"]) as root_file:
    print(root_file.keys())
    tree = root_file["t"]

    raw_edep = tree["RawEdep"].array(library="np") * 1000  # Convert to keV

    gamma_energy = test_row["energy_keV"]

    full_energy_mask = np.isclose(raw_edep, gamma_energy, atol=0.001, rtol=0)

    full_energy_counts = np.count_nonzero(full_energy_mask)

    peak_efficiency = full_energy_counts / len(raw_edep)

    arrays = tree.arrays(["RawEdep", "fStepEnergy", "fStepX", "fStepY", "fStepZ"], entry_stop=100_000, library="ak")

    step_energy = arrays["fStepEnergy"] * 1000

    step_x = arrays["fStepX"]
    step_y = arrays["fStepY"]
    step_z = arrays["fStepZ"]

    event_energy = arrays["RawEdep"] * 1000

    plt.figure(figsize=(12, 6))

    plt.hist(raw_edep[raw_edep > 0], bins = np.arange(0, 701, 1), histtype="step", color="blue", label="RawEdep")

    plt.xlabel("Energy (keV)")
    plt.ylabel("Counts per keV")
    plt.title("RC110 - Cs137 Raw Simulated Spectrum")
    plt.xlim(0, 700)
    plt.yscale("log")
    plt.grid(alpha=0.3)
    plt.tight_layout()

def load_simulation(filepath):

    with uproot.open(filepath) as root_file:

        tree = root_file["t"]

        n_events = tree.num_entries

        arrays = tree.arrays(
            [
                "RawEdep",
                "fStepEnergy",
                "fStepX",
                "fStepY",
                "fStepZ"
            ],
            library="ak"
        )

    # Retain only events with energy deposition
    mask = arrays["RawEdep"] > 0

    arrays = arrays[mask]

    # Extract energies in keV
    raw_edep = arrays["RawEdep"] * 1000

    step_energy = arrays["fStepEnergy"] * 1000

    # Extract interaction coordinates in mm
    step_x = arrays["fStepX"]
    step_y = arrays["fStepY"]
    step_z = arrays["fStepZ"]

    return {
        "n_events": n_events,
        "raw_edep": raw_edep,
        "step_energy": step_energy,
        "step_x": step_x,
        "step_y": step_y,
        "step_z": step_z
    }
    
sim = load_simulation(test_row["filepath"])

print(f"Simulated events: {sim['n_events']:,}")
print(f"Detected events: {len(sim['raw_edep']):,}")
print(f"Total steps: {ak.sum(ak.num(sim['step_energy'])):,}")

for axis in ["step_x", "step_y", "step_z"]:

    coordinates = sim[axis]

    print(
        f"{axis}: "
        f"min = {ak.min(coordinates):.6f} mm, "
        f"max = {ak.max(coordinates):.6f} mm"
    )

steps_per_event = ak.num(sim["step_energy"])

print(f"Mean steps: {ak.mean(steps_per_event):.2f}")
print(f"Maximum steps: {ak.max(steps_per_event)}")
print(f"Minimum steps: {ak.min(steps_per_event)}")

full_energy_mask = np.isclose(
    sim["raw_edep"],
    test_row["energy_keV"],
    atol=0.001,
    rtol=0
)

full_energy_steps = steps_per_event[full_energy_mask]

partial_energy_steps = steps_per_event[~full_energy_mask]

print(
    f"Mean steps, full energy: "
    f"{ak.mean(full_energy_steps):.2f}"
)

print(
    f"Mean steps, partial energy: "
    f"{ak.mean(partial_energy_steps):.2f}"
)

weighted_energy = optical_correction(sim, optical_interpolator)

reconstructed_energy = weighted_energy / eta_ref

print(f"Maximum weighted energy: {weighted_energy.max():.4f}")
print(f"Mean weighted energy: {weighted_energy.mean():.4f}")

print(f"Max reconstructed energy: {reconstructed_energy.max():.4f}")
print(f"Mean reconstructed energy: {reconstructed_energy.mean():4f}")

full_energy_mask = np.isclose(
    ak.to_numpy(sim["raw_edep"]),
    test_row["energy_keV"],
    atol=0.001,
    rtol=0
)

full_energy_weighted = weighted_energy[full_energy_mask]

effective_efficiency = (
    full_energy_weighted / test_row["energy_keV"]
)

print(f"Mean collection efficiency: {effective_efficiency.mean():.6f}")
print(f"Standard deviation: {effective_efficiency.std():.6f}")
print(f"Relative standard deviation: {effective_efficiency.std() / effective_efficiency.mean():.4%}")

eff_counts, eff_edges = np.histogram(
    effective_efficiency,
    bins=300
)

fig, ax = plt.subplots(figsize=(12, 6))

ax.stairs(
    eff_counts,
    eff_edges,
    color="blue"
)

ax.axvline(
    np.mean(effective_efficiency),
    color="red",
    linestyle="--",
    label="Mean"
)

ax.axvline(
    np.median(effective_efficiency),
    color="green",
    linestyle="--",
    label="Median"
)

ax.set_xlabel("Effective optical collection efficiency")
ax.set_ylabel("Counts")
ax.set_title("Cs-137 Full-Energy Event Collection Efficiency")

ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()

percentiles = [0, 1, 5, 16, 25, 50, 75, 84, 95, 99, 100]

for p in percentiles:

    value = np.percentile(effective_efficiency, p)

    print(f"{p:3d}th percentile: {value:.6f}")

plt.figure(figsize=(12, 6))

plt.hist(
    reconstructed_energy,
    bins=1000,
    histtype="step",
    color="blue"
)

plt.xlabel("Reconstructed energy (keV)")
plt.ylabel("Counts")
plt.title("RC110 — Optically Weighted, Uncalibrated Cs-137 Spectrum")
plt.yscale("log")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()

eff_centers = (eff_edges[:-1] + eff_edges[1:]) / 2

peak_index = np.argmax(eff_counts)

peak_position = eff_centers[peak_index]

half_max = eff_counts[peak_index] / 2

left_idx = np.where(
    eff_counts[:peak_index] < half_max
)[0][-1]

right_idx = np.where(
    eff_counts[peak_index:] < half_max
)[0][0] + peak_index

left_crossing = np.interp(
    half_max,
    eff_counts[left_idx:left_idx + 2],
    eff_centers[left_idx:left_idx + 2]
)

right_crossing = np.interp(
    half_max,
    eff_counts[right_idx - 1:right_idx + 1][::-1],
    eff_centers[right_idx - 1:right_idx + 1][::-1]
)

optical_fwhm = right_crossing - left_crossing

optical_resolution = optical_fwhm / peak_position

optical_fwhm_kev = optical_resolution * test_row["energy_keV"]

print(f"Peak efficiency: {peak_position:.6f}")
print(f"Optical FWHM: {optical_fwhm:.6f}")
print(f"Optical resolution: {optical_resolution:.3%}")
print(f"Optical FWHM in keV: {optical_fwhm_kev:.3f}")

def energy_centroid(sim, axis):

    numerator = ak.sum(
        sim["step_energy"] * sim[axis],
        axis=1
    )

    denominator = sim["raw_edep"]

    return ak.to_numpy(numerator / denominator)

x_centroid = energy_centroid(sim, "step_x")[full_energy_mask]
y_centroid = energy_centroid(sim, "step_y")[full_energy_mask]
z_centroid = energy_centroid(sim, "step_z")[full_energy_mask]

""" distance = np.sqrt(
    x_centroid**2
    + (y_centroid - 7)**2
    + z_centroid**2
)

fig, ax = plt.subplots(figsize=(12, 6))

scatter = ax.scatter(
    distance,
    effective_efficiency,
    c=y_centroid,
    cmap="viridis",
    s=3,
    alpha=0.5
)

fig.colorbar(scatter, ax=ax, label="Y centroid (mm)")

ax.set_xlabel("Distance from SiPM centre (mm)")
ax.set_ylabel("Effective collection efficiency")
ax.set_title("RC110 — Optical Collection vs SiPM Distance")

ax.grid(alpha=0.3)

plt.tight_layout()
plt.show()

fig, axes = plt.subplots(
    2, 3,
    figsize=(15, 9),
    constrained_layout=True
)

y_positions = [-6.999, -3.5, 0, 3.5, 6.0, 6.999]

vmin = efficiency_grid.min()
vmax = efficiency_grid.max()

for ax, y_target in zip(axes.flat, y_positions):

    idx = np.argmin(np.abs(y_grid - y_target))

    image = ax.imshow(
        efficiency_grid[:, idx, :].T,
        origin="lower",
        extent=[
            x_grid.min(), x_grid.max(),
            z_grid.min(), z_grid.max()
        ],
        cmap="inferno",
        vmin=vmin,
        vmax=vmax,
        interpolation="nearest"
    )

    ax.set_title(f"Y = {y_grid[idx]:.3f} mm")
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Z (mm)")

fig.colorbar(
    image,
    ax=axes,
    label="Optical collection efficiency"
)

fig.suptitle("RC110 — Optical Collection Efficiency Map")

plt.show()

idx = np.argmin(np.abs(z_grid))

fig, ax = plt.subplots(figsize=(8, 7))

image = ax.imshow(
    efficiency_grid[:, :, idx].T,
    origin="lower",
    extent=[
        x_grid.min(), x_grid.max(),
        y_grid.min(), y_grid.max()
    ],
    cmap="inferno",
    interpolation="nearest"
)

ax.plot(
    [-3, 3],
    [6.999, 6.999],
    color="cyan",
    linewidth=5,
    label="SiPM"
)

ax.set_xlabel("X (mm)")
ax.set_ylabel("Y (mm)")
ax.set_title(f"RC110 Optical Map — Z = {z_grid[idx]:.3f} mm")
ax.legend()

fig.colorbar(image, ax=ax, label="Collection efficiency")

plt.tight_layout()
plt.show() """

eta_calibration = peak_position

calibrated_energy = weighted_energy / eta_calibration

plt.figure(figsize=(12, 6))

plt.hist(
    calibrated_energy,
    bins=np.arange(0, 1401, 1),
    histtype="step",
    color="blue",
    label="Optically weighted spectrum"
)

plt.axvline(
    test_row["energy_keV"],
    color="red",
    linestyle="--",
    label="661.655 keV"
)

plt.xlabel("Energy (keV)")
plt.ylabel("Counts per keV")
plt.title("RC110 — Optically Weighted, Calibrated Cs-137 Spectrum")
plt.yscale("log")
plt.xlim(0, 1400)
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.show()
