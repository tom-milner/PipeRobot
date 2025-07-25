import matplotlib.pyplot as plt
import numpy as np
from blume.table import table

linestyles = ["--", "-.", "-", ":"]
colors = [
    "#D62828",  # Strong Red
    "#003049",  # Deep Blue
    "#F77F00",  # Vivid Orange
    "#2A9D8F",
]  # Teal Green


def plot_simple_svaj(s, v, a, j, theta, curve_name):
    fig, axs = plt.subplots(4, 1, figsize=(10, 8), sharex=True, layout="constrained")

    axs[0].plot(theta, s, label="Displacement (s)")
    axs[0].set_ylabel("Normalised s")
    axs[0].grid(True)
    axs[0].set_title("a) Displacement s")

    axs[1].plot(theta, v, color="orange", label="Velocity (v)")
    axs[1].set_ylabel("Normalised v")
    axs[1].grid(True)
    # axs[1].legend(loc="best")
    axs[1].set_title("b) Velocity v")
    axs[1].set_xticks(np.arange(0, 1.1, 0.1))

    axs[2].plot(theta, a, color="green", label="Acceleration (a)")
    axs[2].set_ylabel("Normalised a")
    axs[2].grid(True)
    # axs[2].legend(loc="best")
    axs[2].set_title("c) Acceleration a")
    axs[2].set_xticks(np.arange(0, 1.1, 0.1))

    axs[3].plot(theta, j, label="Jerk (j)", color="red")
    axs[3].set_ylabel("Normalised j")
    axs[3].set_xlabel("Cam Angle (normalised)")
    axs[3].grid(True)
    # axs[3].legend(loc="best")
    axs[3].set_title("d) Jerk j")
    axs[3].set_xticks(np.arange(0, 1.1, 0.1))

    fig.suptitle(f"SVAJ Diagram of {curve_name} Cam")
    axs[3].set_xlim([0, 1])

    return fig, axs


def add_table(ax, data):
    table_bbox = [1.03, 0.2, 0.3, 0.6]
    table(
        ax,
        data,
        loc="center right",
        cellLoc="center",
        bbox=table_bbox,
    )


def plot_rpms_lines_table(ax, x, y, y_label, title, rpms, table_header):
    [
        ax.plot(
            x,
            line,
            label=f"{rpms[idx]} RPM",
            linestyle=linestyles[idx],
            color=colors[idx],
        )
        for (idx, line) in enumerate(y)
    ]

    ax.set_ylabel(y_label)
    ax.grid(True)
    ax.legend(loc="best")
    ax.set_title(title)
    ax.ticklabel_format(axis="both", style="sci", scilimits=(0, 3))
    ax.set_xticks(np.arange(0, 1.1, 0.1))

    data_table = [["RPM", table_header]]
    data_table.extend(
        [[rpms[idx], f"{max(y[idx]):.2e}"] for (idx, rpm) in enumerate(rpms)]
    )
    add_table(ax, data_table)


def plot_mapped_svaj(
    s, v, a, j, theta, stroke_length, cam_shaft_diam, motor_rpms, curve_name
):

    # Plotting
    fig, axs = plt.subplots(4, 1, figsize=(10, 8), sharex=True, layout="constrained")

    # First, plot displacement.
    axs[0].plot(theta, s, label="Displacement (s)")

    # Format displacement plot.
    axs[0].ticklabel_format(axis="both", style="sci", scilimits=(0, 0))
    axs[0].set_ylabel("s $(mm)$")
    axs[0].grid(True)
    axs[0].set_title("a) Displacement s")
    axs[0].set_yticks(np.arange(0, max(s) + 1, 1))

    # Add displacement table.
    data_table = [
        ["Cam\nRadius", "Stroke\nLength"],
        [f"{cam_shaft_diam/2}mm", f"{stroke_length}mm"],
    ]
    add_table(axs[0], data_table)

    # Plot velocity.
    plot_rpms_lines_table(
        axs[1], theta, v, "v $(mm/s)$", "b) Velocity v", motor_rpms, "Max Vel"
    )

    # Plot acceleration.
    plot_rpms_lines_table(
        axs[2], theta, a, "a $(mm/s^2)$", "c) Acceleration a", motor_rpms, "Max Acc"
    )

    # Plot jerk.
    plot_rpms_lines_table(
        axs[3], theta, j, "j $(mm/s^3)$", "d) Jerk j", motor_rpms, "Max Jerk"
    )

    fig.suptitle(f"SVAJ Diagram of {curve_name} Cam")
    axs[3].set_xlim([0, 1])
    axs[3].set_xlabel("Cam Angle (normalised)")
