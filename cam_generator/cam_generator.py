import numpy as np
import matplotlib.pyplot as plt
import cam_utils, plot_utils
import matplotlib.backends.backend_pdf
import copy


def create_fusion_csv(name, x, y):
    # Put data into csv format.
    csv_data = np.transpose([x, y])

    # Divide by 10 - Fusion CSV plugin uses cm, weirdly.
    csv_data = np.divide(csv_data, 10)

    # Save to file
    np.savetxt(f"{name}.csv", csv_data, fmt="%f", delimiter=",")


def plot_force(cam: cam_utils.Cam, rpms):

    cams = []
    for rpm in rpms:
        new_cam = copy.deepcopy(cam)
        new_cam.calc_rpm(rpm)
        cams.append(new_cam)

    theta = cams[0].theta
    friction = [cam.friction() for cam in cams]
    rpms = [cam.rpm() for cam in cams]

    fig, ax = plot_utils.plot_standalone(
        theta,
        friction,
        "Force (N)",
        f"Friction of {cams[0].curve_name} Cam ({cams[0].mass*1000:.2f}g Mass)",
        "Max Force",
        rpms,
    )

    ax2 = ax[0].twinx()
    ax2_color = "Blue"
    ax2.set_ylabel("Displacement (mm)", color=ax2_color)
    ax2.plot(
        theta,
        cams[0].s_mapped * 1000,
        linestyle=":",
        label="Displacement",
        color=ax2_color,
    )
    ax2.tick_params(axis="y", labelcolor=ax2_color)

    sf = 1.2
    max_s = max(cams[0].s_mapped * 1000)
    y_top = max_s * sf
    ax2.set_ylim([-y_top, y_top])

    lines, labels = ax[0].get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax[0].legend(lines2 + lines, labels2 + labels)

    plt.savefig(
        f"{cams[0].curve_name}_cam_force.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
    )

    return fig, ax


def plot_torque(cam: cam_utils.Cam, rpms):
    # Plot torque for each RPM

    L = 1  # External load (i.e. friction coefficients) (N)
    torques = []
    for rpm in rpms:
        omega = rpm / 60 * 2 * np.pi
        cam.calc_omega(omega)
        torques.append(cam.torque(L))

    figs = []
    fig, ax = plot_utils.plot_standalone(
        cam.theta,
        torques,
        "Torque (kg·mm)",
        f"Torque Requirements of {cam.curve_name} Cam ({cam.mass*1000:.2f}g with {L}N Load)",
        "Max Torque",
        rpms,
    )
    figs.append(fig)

    # Add displacement to the plot.
    ax2 = ax[0].twinx()
    ax2_color = "Blue"
    ax2.set_ylabel("Displacement (mm)", color=ax2_color)
    ax2.plot(
        cam.theta,
        cam.s_mapped * 1000,
        linestyle=":",
        label="Displacement",
        color=ax2_color,
    )
    ax2.tick_params(axis="y", labelcolor=ax2_color)

    sf = 1.2
    max_s = max(cam.s_mapped * 1000)
    y_top = max_s * sf
    ax2.set_ylim([-y_top, y_top])

    lines, labels = ax[0].get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax[0].legend(lines2 + lines, labels2 + labels, loc="lower left")
    plt.savefig(
        f"{cam.curve_name}_cam_torque.pdf", dpi=300, format="pdf", bbox_inches="tight"
    )

    # Add a plot for motor vs cam torques.
    fig2, ax = plt.subplots(
        1,
        2,
        figsize=(10, 3),
        layout="constrained",
        gridspec_kw={"width_ratios": [1, 1]},
    )
    figs.append(fig2)

    # calculate more torques.
    rpms = np.linspace(1, 500, 1000)
    torques = []
    for rpm in rpms:
        omega = rpm / 60 * 2 * np.pi
        cam.calc_omega(omega)
        torques.append(cam.torque(L))

    max_t = np.array([max(t) for t in torques])
    micro_metals = [
        ["(A)", "1400", "15:1", "MP", 1400 - 670 * max_t],
        ["(B)", "720", "30:1", "MP", 660 - 200 * max_t],
        ["(C)", "650", "50:1", "HPCB", 620 - 85 * max_t],
        ["(D)", "590", "50:1", "HP", 590 - 68 * max_t],
        ["(E)", "420", "50:1", "MP", 390 - (72 * max_t)],
        ["(F)", "290", "75:1", "MP", 270 - 35 * max_t],
        ["(G)", "220", "100:1", "MP", 210 - (22 * max_t)],
    ]

    ax[0].plot(max_t, rpms, label="Cam Driving Torque", linestyle="--")
    # ax[0].scatter(max_t, rpms)
    [
        ax[0].plot(max_t, motor[-1], label=f"Motor {motor[0]}", linewidth=1.5)
        for motor in micro_metals
    ]

    inter_torques = []
    inter_rpms = []
    for motor in micro_metals:
        motor_rpm = motor[-1]
        idx = np.argwhere(np.diff(np.sign(rpms - motor_rpm))).flatten()
        inter_torques.append(max_t[idx])
        inter_rpms.append(rpms[idx])

    # Add table.
    data_table = [
        [
            "Motor",
            "Max\nRPM",
            "Ratio",
            "Power",
            "Operating\nRPM",
            "Operating\nTorque\n(kgmm)",
        ]
    ]
    for idx, r in enumerate(inter_rpms):
        data_table.append(
            [
                micro_metals[idx][0],
                micro_metals[idx][1],
                micro_metals[idx][2],
                micro_metals[idx][3],
                f"{r[0]:.1f}",
                f"{inter_torques[idx][0]:.1f}",
            ]
        )
    matplotlib.table.PAD = 0.3
    t = ax[1].table(data_table, loc="center", cellLoc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(10)
    t.auto_set_column_width(col=[0, 1, 2, 4, 5])
    t.scale(1, 1.5)
    ax[1].set_axis_off()
    for r in range(0, len(data_table[0])):
        cell = t[0, r]
        cell.set_height(0.25)

    ax[0].scatter(inter_torques, inter_rpms, marker="x", color="black", zorder=2)
    ax[0].set_xlabel("Torque (kgmm)")
    ax[0].set_ylabel("RPM")
    ax[0].set_ylim([0, 1.1 * max(inter_rpms)])
    ax[0].set_xticks(np.arange(0, 11, 1))
    ax[0].set_xlim([0.95 * min(inter_torques), max(inter_torques) * 1.1])
    # ax[0].grid(which="both")
    ax[0].legend(loc="lower right", ncols=2)
    ax[0].set_title(
        f"{cam.curve_name} Cam Motor Selection ({cam.mass*1000:.2f}g with {L}N Load)"
    )
    # ax.ticklabel_format(axis="both", style="sci", scilimits=(0, 3))
    # ax.set_xticks(np.arange(0, 1.1, 0.1))
    plt.savefig(
        f"{cam.curve_name}_cam_motor_torque.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
    )

    return figs


def calc_cam(cam: cam_utils.Cam):
    figs = []
    fig, axs = plot_utils.plot_simple_svaj(cam)
    figs.append(fig)

    # Map the cam
    stroke_length = 5 / 1000  # m
    cam_shaft_diam = 5 / 1000  # m
    # # mass = 3.94 / 1000  # Just cam, in kg.
    mass = 31.04 / 1000  # Whole robot, in kg.

    cam.set_props(mass, stroke_length, cam_shaft_diam)
    rpms = [200, 400, 600]

    fig, axs = plot_utils.plot_mapped_svaj(cam, rpms)
    plt.savefig(
        f"{cam.curve_name}_cam_mapped.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
    )
    figs.append(fig)

    # Export cam points.
    cam.calc_omega(rpms[0])
    create_fusion_csv(f"{cam.curve_name}_cam_path", cam.theta_mapped, cam.s_mapped)

    # Plot force requirements.
    fig, ax = plot_force(cam, rpms)
    figs.append(fig)

    # Calculate torque
    torque_figs = plot_torque(cam, rpms)
    figs.extend(torque_figs)

    pdf = matplotlib.backends.backend_pdf.PdfPages(f"{cam.curve_name}.pdf")
    for fig in figs:  ## will open an empty extra figure :(
        pdf.savefig(fig)
    pdf.close()


def main():
    plt.rcParams.update({"font.size": 11})

    curves = [
        ["Cycloidal", cam_utils.generate_symmetrical_cycloid_svaj],
        ["Sine Squared", cam_utils.generate_sin_squared_svaj],
        ["Polynomial", cam_utils.generate_polynomial_svaj],
    ]

    for curve in curves:
        s, v, a, j, theta = curve[1]()
        curve_name = curve[0]

        cam = cam_utils.Cam(s, v, a, j, theta, curve_name)
        calc_cam(cam)


if __name__ == "__main__":
    main()
