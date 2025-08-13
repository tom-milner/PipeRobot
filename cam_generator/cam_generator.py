import numpy as np
import matplotlib.pyplot as plt
import cam_utils, plot_utils
import matplotlib.backends.backend_pdf
import copy

plots_dir = "plots"
csv_dir = "cam_paths"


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
    inertia = [cam.inertia() for cam in cams]
    rpms = [cam.rpm() for cam in cams]

    fig, ax = plot_utils.plot_standalone(
        theta,
        inertia,
        "Force (N)",
        f"Inertial Load of {cams[0].curve_name} Cam ($m_f={cams[0].front_mass*1000:.2f}$g, $m_b={cams[0].back_mass*1000:.2f}$g)",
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
        f"{plots_dir}/{cams[0].curve_name}_cam_force.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
    )

    return fig, ax


def plot_torque(cam: cam_utils.Cam, rpms, load):
    # Plot torque for each RPM

    L = load  # External load
    directed_load = np.sign(cam.v_mapped) * ([load] * len(cam.v_mapped))
    torques = []
    for rpm in rpms:
        omega = rpm / 60 * 2 * np.pi
        cam.calc_omega(omega)
        torques.append(cam.torque(directed_load))

    figs = []
    fig, ax = plot_utils.plot_standalone(
        cam.theta,
        torques,
        "Torque (kg·mm)",
        f"Torque Requirements of {cam.curve_name} Cam ($L={cam.stroke_length*1000}$mm, $m_f={cam.front_mass*1000:.2f}$g, $m_b={cam.back_mass*1000:.2f}$g, $F_F={L}$N Load)",
        "Max Torque",
        rpms,
    )
    sf = 1.2
    max_t = max([max(np.abs(t)) for t in torques])
    y_top = max_t * sf
    ax[0].set_ylim([-y_top, y_top])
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
    ax[0].legend(lines2 + lines, labels2 + labels, loc="lower left", ncols=2)
    plt.savefig(
        f"{plots_dir}/{cam.curve_name}_cam_torque.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
    )

    # Add a plot for motor vs cam torques.
    fig2, ax = plt.subplots(
        1,
        2,
        figsize=(11, 3),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.2, 1]},
    )
    figs.append(fig2)

    # calculate more torques.
    rpms = np.linspace(0.1, 900, 1000)
    torques = []
    for rpm in rpms:
        omega = rpm / 60 * 2 * np.pi
        cam.calc_omega(omega)
        torques.append(cam.torque(directed_load))

    max_t = np.array([max(t) for t in torques])
    avg_t = np.array([np.mean(np.where(t < 0, 0, t)) for t in torques])
    micro_metals = [
        ["(A)", "1400", "15:1", "MP", (1400 - rpms) / 670],
        ["(B)", "720", "30:1", "MP", (660 - rpms) / 200],
        # ["(C)", "650", "50:1", "HPCB", (620 - rpms) / 85],
        ["(C)", "590", "50:1", "HP", (590 - rpms) / 68],
        ["(D)", "420", "50:1", "MP", (390 - rpms) / 72],
        # ["(F)", "290", "75:1", "MP", (270 - rpms) / 35],
        ["(E)", "220", "100:1", "MP", (210 - rpms) / 22],
    ]

    # ax[0].plot(max_t, rpms, label="Max Cam Driving Torque", linestyle="--")
    # ax[0].plot(avg_t, rpms, label="Avg Cam Driving Torque", linestyle="--")
    ax[0].plot(rpms, avg_t, label="Avg Cam Torque", linestyle="--")
    ax[0].plot(rpms, max_t, label="Max Cam Torque", linestyle="-.")
    # ax[0].scatter(max_t, rpms)
    [
        # ax[0].plot(avg_t, motor[-1], label=f"Motor {motor[0]}", linewidth=1.5)
        ax[0].plot(rpms, motor[-1], label=f"Motor {motor[0]}", linewidth=1.5)
        for motor in micro_metals
    ]

    max_inter_torques = []
    max_inter_rpms = []
    avg_inter_torques = []
    avg_inter_rpms = []
    for motor in micro_metals:
        motor_t = motor[-1]
        idx = np.argwhere(np.diff(np.sign(max_t - motor_t))).flatten()
        if len(idx) != 0:
            idx = idx[0]
            max_inter_torques.append(max_t[idx])
            max_inter_rpms.append(rpms[idx])
        else:
            max_inter_torques.append(None)
            max_inter_rpms.append(None)

        idx = np.argwhere(np.diff(np.sign(avg_t - motor_t))).flatten()
        if len(idx) != 0:
            idx = idx[0]
            avg_inter_torques.append(avg_t[idx])
            avg_inter_rpms.append(rpms[idx])
        else:
            avg_inter_torques.append(None)
            avg_inter_rpms.append(None)

    # Add table.
    data_table = [
        [
            "Motor",
            "Max RPM",
            # "Gear\nRatio",
            # "Power",
            "Max Torque\n(kgmm)",
            "Avg Torque\n(kgmm)",
            "Avg RPM",
            "Velocity\n(mm/s)",
        ]
    ]
    for idx, motor in enumerate(micro_metals):

        data_table.append(
            [
                motor[0],
                motor[1],
                # motor[2],
                # motor[3],
                (
                    f"{max_inter_torques[idx]:.2f}"
                    if max_inter_torques[idx] is not None
                    else "NA"
                ),
                (
                    f"{avg_inter_torques[idx]:.2f}"
                    if avg_inter_torques[idx] is not None
                    else "NA"
                ),
                (
                    f"{avg_inter_rpms[idx]:.2f}"
                    if avg_inter_rpms[idx] is not None
                    else "NA"
                ),
                f"{(avg_inter_rpms[idx] / 60 * cam.stroke_length*1000):.2f}",
            ]
        )
    matplotlib.table.PAD = 0.3
    t = ax[1].table(data_table, loc="center", cellLoc="center", edges="open")
    t.auto_set_font_size(False)
    t.set_fontsize(11)
    t.auto_set_column_width(col=[0, 1, 2, 3, 4, 5, 6])
    t.scale(1, 1.5)
    ax[1].set_axis_off()
    for r in range(0, len(data_table[0])):
        cell = t[0, r]
        cell.set_height(0.25)

    # ax[0].scatter(inter_torques, inter_rpms, marker="x", color="black", zorder=2)
    all_inter_rpms = np.concat([max_inter_rpms, avg_inter_rpms])
    all_inter_t = np.concat([max_inter_torques, avg_inter_torques])
    all_inter_t = all_inter_t[all_inter_t != np.array(None)]
    all_inter_rpms = all_inter_rpms[all_inter_rpms != np.array(None)]
    ax[0].scatter(
        all_inter_rpms, all_inter_t, marker="x", color="black", zorder=2, linewidth=0.5
    )

    ax[0].set_ylabel("Torque (kgmm)")
    ax[0].set_xlabel("$\\omega$ (RPM)")
    ax[0].set_xlim([0, 1.1 * max(all_inter_rpms)])
    # ax[0].set_xticks(np.arange(0, 11, 1))
    # ax[0].set_ylim([0.9 * min(all_inter_t), max(all_inter_t) * 1.7])
    ax[0].set_ylim([0, max(all_inter_t) * 1.7])
    # ax[0].grid(which="both")
    ax[0].legend(loc="upper left", ncols=3)
    fig2.suptitle(
        f"{cam.curve_name} Cam Motor Selection ($L={cam.stroke_length*1000}$mm, $m_f={cam.front_mass*1000:.2f}$g, $m_b={cam.back_mass*1000:.2f}$g, $F_F={L}$N)"
    )
    # ax.ticklabel_format(axis="both", style="sci", scilimits=(0, 3))
    # ax.set_xticks(np.arange(0, 1.1, 0.1))
    plt.savefig(
        f"{plots_dir}/{cam.curve_name}_cam_motor_torque.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
    )

    return figs


def calc_cam(cam: cam_utils.Cam):
    figs = []
    fig, axs = plot_utils.plot_simple_svaj(cam)
    plt.savefig(
        f"{plots_dir}/{cam.curve_name}_simple.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
    )
    figs.append(fig)

    # Map the cam
    stroke_length = 5 / 1000  # m
    # stroke_length = 3 / 1000  # m
    cam_shaft_diam = 5 / 1000  # m

    f_mass = 8.77 / 1000  # Front of the robot, with bristles.
    b_mass = 31.04 / 1000  # Back of the robot, with motor etc.
    # f_mass = b_mass = 3.94 / 1000  # Just cam, in kg.

    load = 0.59  # Bristle Assembly C
    # load = 1.58  # Bristle Assembly D
    # load = 0.21  # Bristle Assembly A
    # load = 0

    cam.set_props(f_mass, b_mass, stroke_length, cam_shaft_diam)
    # rpms = [100, 300, 500, 700]
    rpms = [200, 400, 600, 800]

    fig, axs = plot_utils.plot_mapped_svaj(cam, rpms)
    plt.savefig(
        f"{plots_dir}/{cam.curve_name}_cam_mapped.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
    )
    figs.append(fig)

    # Export cam points.
    cam.calc_omega(rpms[0])
    create_fusion_csv(
        f"{csv_dir}/{cam.curve_name}_cam_path", cam.theta_mapped, cam.s_mapped
    )

    # Plot force requirements.
    fig, ax = plot_force(cam, rpms)
    figs.append(fig)

    # Calculate torque
    torque_figs = plot_torque(cam, rpms, load)
    figs.extend(torque_figs)

    pdf = matplotlib.backends.backend_pdf.PdfPages(f"{plots_dir}/{cam.curve_name}.pdf")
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
