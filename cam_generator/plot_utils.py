import matplotlib.pyplot as plt
import matplotlib
import numpy as np
from cam_utils import Cam
import copy

linestyles = ["--", "-.", "-", (0, (3, 1, 1, 1.1, 1))]
colors = [
    "#D62828",  # Strong Red
    "#003049",  # Deep Blue
    "#F77F00",  # Vivid Orange
    "#2A9D8F",
]  # Teal Green

subplot_ratio = [5, 1]


def plot_simple_svaj(cam: Cam):
    s, v, a, j, theta = cam.norm_svaj()

    fig, axs = plt.subplots(4, 1, figsize=(10, 8), sharex=True, layout="constrained")

    axs[0].plot(theta, s, label="Displacement (s)")
    axs[0].set_ylabel("$s \\quad (mm)$")
    axs[0].grid(True)
    axs[0].set_title("a) Displacement")

    axs[1].plot(theta, v, color="orange", label="Velocity (v)")
    axs[1].set_ylabel("$v \\quad (mm/s)$")
    axs[1].grid(True)
    # axs[1].legend(loc="best")
    axs[1].set_title("b) Velocity")
    axs[1].set_xticks(np.arange(0, 1.1, 0.1))

    axs[2].plot(theta, a, color="green", label="Acceleration (a)")
    axs[2].set_ylabel("$a \\quad (mm/s^2)$")
    axs[2].grid(True)
    # axs[2].legend(loc="best")
    axs[2].set_title("c) Acceleration")
    axs[2].set_xticks(np.arange(0, 1.1, 0.1))

    axs[3].plot(theta, j, label="Jerk (j)", color="red")
    axs[3].set_ylabel("$j \\quad (mm/s^3)$")
    axs[3].set_xlabel("$\\theta$ (normalised)")
    axs[3].grid(True)
    # axs[3].legend(loc="best")
    axs[3].set_title("d) Jerk")
    axs[3].set_xticks(np.arange(0, 1.1, 0.1))

    fig.suptitle(f"SVAJ Diagram of {cam.curve_name} Cam")
    axs[3].set_xlim([0, 1])

    return fig, axs


def add_table(ax, data):
    # table_bbox = [1.15, 0.2, 0.3, 0.6]
    matplotlib.table.PAD = 0.3
    t = ax.table(data, loc="center", cellLoc="center")
    # t.scale(1, 2)
    t.auto_set_font_size(False)
    t.set_fontsize(10)
    t.auto_set_column_width(col=[0, 1])
    t.scale(1, 1.5)
    ax.set_axis_off()


def plot_standalone(x, y, y_label, title, table_header, motor_rpms):
    fig, ax = plt.subplots(
        1,
        2,
        figsize=(10, 3),
        layout="constrained",
        gridspec_kw={"width_ratios": subplot_ratio},
    )

    plot_rpms_lines_table(
        ax,
        x,
        y,
        y_label,
        title,
        motor_rpms,
        table_header,
    )
    ax[0].set_xlabel("$\\theta$ (normalised)")
    ax[0].set_xlim([0, 1])
    return fig, ax


def plot_rpms_lines_table(ax, x, y, y_label, title, rpms, table_header):
    [
        ax[0].plot(
            x,
            line,
            label=f"{rpms[idx]:.0f} RPM",
            linestyle=linestyles[idx],
            color=colors[idx],
        )
        for (idx, line) in enumerate(y)
    ]

    ax[0].set_ylabel(y_label)
    # ax[0].grid(True)
    ax[0].legend(loc="lower left", ncols=2)
    ax[0].set_title(title)
    ax[0].ticklabel_format(axis="both", style="sci", scilimits=(0, 3))
    ax[0].set_xticks(np.arange(0, 1.1, 0.1))

    data_table = [["RPM", table_header]]
    maxes = [max(y[idx]) for (idx, rpm) in enumerate(rpms)]
    data_table.extend(
        [
            [f"{rpms[idx]:.0f}", f"{maxes[idx]:{'.2e' if maxes[idx]>999 else ".2f"}}"]
            for (idx, rpm) in enumerate(rpms)
        ]
    )
    add_table(ax[1], data_table)


def plot_mapped_svaj(cam: list, rpms):

    cams = []
    for rpm in rpms:
        new_cam = copy.deepcopy(cam)
        new_cam.calc_rpm(rpm)
        cams.append(new_cam)

    # Plotting
    fig, axs = plt.subplots(
        4,
        2,
        figsize=(10, 8),
        sharex=True,
        layout="constrained",
        gridspec_kw={"width_ratios": subplot_ratio},
    )

    s_mapped = [cam.s_mapped * 1000 for cam in cams]
    v_mapped = [cam.v_mapped * 1000 for cam in cams]
    a_mapped = [cam.a_mapped * 1000 for cam in cams]
    j_mapped = [cam.j_mapped * 1000 for cam in cams]
    rpms = [cam.rpm() for cam in cams]

    theta = cams[0].theta

    # First, plot displacement of one cam. ASSUMING ALL CAMS ARE SAME DISPLACEMENT!
    axs[0][0].plot(theta, s_mapped[0], label="Displacement (s)")

    # Format displacement plot.
    axs[0][0].ticklabel_format(axis="both", style="sci", scilimits=(0, 0))
    axs[0][0].set_ylabel("$\\dot s \\quad (mm)$")
    # axs[0][0].grid(True)
    axs[0][0].set_title("a) Displacement")
    axs[0][0].set_yticks(np.arange(0, max(s_mapped[0]) + 1, 1))

    # Add displacement table.
    data_table = [
        ["$L$ (mm)"],
        [f"{cams[0].stroke_length*1000}"],
    ]
    add_table(axs[0][1], data_table)

    # Plot velocity.
    plot_rpms_lines_table(
        axs[1],
        theta,
        v_mapped,
        "$\\dot v \\quad (mm/s)$",
        "b) Velocity",
        rpms,
        "Max Vel",
    )

    # Plot acceleration.
    plot_rpms_lines_table(
        axs[2],
        theta,
        a_mapped,
        "$\\dot a \\quad (mm/s^2)$",
        "c) Acceleration",
        rpms,
        "Max Acc",
    )

    # Plot jerk.
    plot_rpms_lines_table(
        axs[3],
        theta,
        j_mapped,
        "$\\dot j \\quad (mm/s^3)$",
        "d) Jerk",
        rpms,
        "Max Jerk",
    )

    fig.suptitle(f"SVAJ Diagram of {cams[0].curve_name} Cam")
    axs[3][0].set_xlim([0, 1])
    axs[3][0].set_xlabel("$\\theta$ (normalised)")

    return fig, axs
