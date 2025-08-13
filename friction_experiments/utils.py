import pandas as pd
import numpy as np

pipe_length = 978
motor_rpm = 420
cam_travel = 5


def calc_ideal_velocity():
    strokes_per_sec = motor_rpm / 60
    avg_vel = cam_travel * strokes_per_sec
    return avg_vel


def parse_friction_data():
    data = pd.read_excel("bristle_friction_data.xlsx")
    entries = data["Bristle Assembly"].dropna()
    last_idx = data.index[-1]

    # Get the ranges of each bristle entry trials.
    ranges = np.append(entries.index.to_numpy(), last_idx + 1)

    assemblies = list()
    for i in range(len(ranges) - 1):

        # Get bristle name.
        name = entries.iloc[i]

        # Extract data.
        slip = data["Slip Trials"][ranges[i] : ranges[i + 1]].dropna().to_numpy()
        anchor = data["Anchor Trials"][ranges[i] : ranges[i + 1]].dropna().to_numpy()
        time = data["Time Trials (s)"][ranges[i] : ranges[i + 1]].dropna().to_numpy()
        time[time == "inf"] = np.inf
        calc_vel = (
            data["Calculated Velocity"][ranges[i] : ranges[i + 1]].dropna().to_numpy()
        )

        calc_vel = calc_vel[0] if len(calc_vel != 0) else 0

        # Compute averages.
        slip_avg = np.average(slip)
        anchor_avg = np.average(anchor)
        time_avg = np.average(time)

        # Get force region.
        force_range = anchor_avg - slip_avg

        # Velocity.
        vel = pipe_length / time_avg

        # Package into dict.
        bristle_data = {
            "name": name,
            "slip": slip,
            "time": time,
            "force_range": force_range,
            "slip_avg": slip_avg,
            "anchor_avg": anchor_avg,
            "time_avg": time_avg,
            "vel": vel,
            "calc_vel": calc_vel,
        }

        assemblies.append(bristle_data)

    return assemblies


if __name__ == "__main__":
    ass = parse_friction_data()
    [print(b["calc_vel"]) for b in ass]
