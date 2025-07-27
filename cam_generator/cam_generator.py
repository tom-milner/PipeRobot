import numpy as np
import matplotlib.pyplot as plt
import cam_utils, plot_utils
import matplotlib.backends.backend_pdf


curve_name = ""


def create_fusion_csv(name, x, y):
    # Put data into csv format.
    csv_data = np.transpose([x, y])

    # Divide by 10 - Fusion CSV plugin uses cm, weirdly.
    csv_data = np.divide(csv_data, 10)

    # Save to file
    np.savetxt(f"{name}.csv", csv_data, fmt="%f", delimiter=",")


def plot_force(s, mass, acc, theta, motor_rpms):

    force_reqs = mass * acc  # F=ma. a classic.

    fig, ax = plot_utils.plot_standalone(
        theta,
        force_reqs,
        "Force (N)",
        f"Force Requirements of {curve_name} Cam ({mass*1000:.2f}g Mass)",
        "Max Force",
        motor_rpms,
    )

    ax2 = ax[0].twinx()
    ax2_color = "Blue"
    ax2.set_ylabel("Displacement (mm)", color=ax2_color)
    ax2.plot(theta, s, linestyle=":", label="Displacement", color=ax2_color)
    ax2.tick_params(axis="y", labelcolor=ax2_color)

    lines, labels = ax[0].get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax[0].legend(lines2 + lines, labels2 + labels)

    plt.savefig(
        f"{curve_name}_cam_force.pdf", dpi=300, format="pdf", bbox_inches="tight"
    )

    return force_reqs, fig, ax


def plot_torque(s, force, v, radius, theta, mass, motor_rpms):
    # Plot torque for each RPM

    L = 0.59  # External load (i.e. friction coefficients) (N)
    omegas = np.divide(np.atleast_2d(motor_rpms).T, 60) * 2 * np.pi
    torque = (L + force) * np.divide(v, omegas)
    torque = torque * (1000 / 9.81)  # Convert N·m to kg·mm

    fig, ax = plot_utils.plot_standalone(
        theta,
        torque,
        "Torque (kg·mm)",
        f"Torque Requirements of {curve_name} Cam ({mass*1000:.2f}g with {L}N Load)",
        "Max Torque",
        motor_rpms,
    )

    # Add displacement to the plot.
    ax2 = ax[0].twinx()
    ax2_color = "Blue"
    ax2.set_ylabel("Displacement (mm)", color=ax2_color)
    ax2.plot(theta, s, linestyle=":", label="Displacement", color=ax2_color)
    ax2.tick_params(axis="y", labelcolor=ax2_color)

    lines, labels = ax[0].get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax[0].legend(lines2 + lines, labels2 + labels)
    plt.savefig(
        f"{curve_name}_cam_torque.pdf", dpi=300, format="pdf", bbox_inches="tight"
    )

    # Add a plot for motor vs cam torques.
    fig, ax = plt.subplots(
        1,
        1,
        figsize=(10, 5),
    )
    maxes = np.array([max(t) for t in torque])
    micro_x = np.linspace(min(maxes), max(maxes), 1000)
    micro_metals = [
        ["1400", 1400 - 670 * micro_x],
        ["720", 660 - 200 * micro_x],
        ["650", 620 - 85 * micro_x],
        ["590", 590 - 68 * micro_x],
        ["420", 390 - (72 * micro_x)],
        ["290", 270 - 35 * micro_x],
        ["220", 210 - (22 * micro_x)],
    ]

    rpms = omegas * 60 / (np.pi * 2)
    ax.plot(maxes, rpms, label="Required Cam Torque")
    [
        ax.plot(micro_x, motor[1], label=f"{motor[0]} RPM Motor")
        for motor in micro_metals
    ]
    ax.set_xlabel("Torque (kgmm)")
    ax.set_ylabel("RPM")
    ax.set_xlim([min(maxes), 10])
    ax.set_ylim([0, 700])
    ax.set_xticks(np.arange(1, 11, 1))
    ax.grid(which="both")
    ax.legend(loc="upper right")
    ax.set_title(f"{curve_name} Cam vs Micro Metal Motor RPMs and Torque")
    # ax.ticklabel_format(axis="both", style="sci", scilimits=(0, 3))
    # ax.set_xticks(np.arange(0, 1.1, 0.1))
    plt.savefig(
        f"{curve_name}_cam_motor_torque.pdf", dpi=300, format="pdf", bbox_inches="tight"
    )

    # rpms = omegas * 60 / (np.pi * 2)
    # ax.plot(maxes, rpms, label="Required Cam Torque")
    # [ax.plot(maxes, motor[1], label=f"{motor[0]} RPM Motor") for motor in micro_metals]
    # ax.set_xlabel("Torque (kgmm)")
    # ax.set_ylabel("RPM")
    # ax.set_xlim([min(maxes), 10])
    # ax.set_ylim([0, max(rpms)])
    # ax.grid("both")
    # ax.legend(loc="upper right")
    # ax.set_title(f"{curve_name} Cam vs Micro Metal Motor RPMs and Torque")
    # # ax.ticklabel_format(axis="both", style="sci", scilimits=(0, 3))
    # # ax.set_xticks(np.arange(0, 1.1, 0.1))
    # plt.savefig(
    #     f"{curve_name}_cam_motor_torque.pdf", dpi=300, format="pdf", bbox_inches="tight"
    # )

    return fig


def calc_cam(s, v, a, j, theta):
    figs = []
    fig, axs = plot_utils.plot_simple_svaj(s, v, a, j, theta, curve_name)
    figs.append(fig)

    # Map to cam.
    stroke_length = 5  # mm
    cam_shaft_diam = 5  # mm
    # motor_rpms = [2200, 1750, 420, 220]
    # motor_rpms = [290, 420, 720]
    # motor_rpms = np.arange(50, 750, 50)
    motor_rpms = np.arange(100, 1500, 200)

    s_m, v_m, a_m, j_m, theta_m = cam_utils.map_svaj_onto_cam(
        s, v, a, j, theta, stroke_length, motor_rpms, cam_shaft_diam
    )
    fig, axs = plot_utils.plot_mapped_svaj(
        s_m, v_m, a_m, j_m, theta, stroke_length, cam_shaft_diam, motor_rpms, curve_name
    )
    plt.savefig(
        f"{curve_name}_cam_mapped.pdf", dpi=300, format="pdf", bbox_inches="tight"
    )
    figs.append(fig)

    # Export cam points.
    create_fusion_csv(f"{curve_name}_cam_path", theta_m, s_m)

    # Plot force requirements.
    # mass = 3.94 / 1000  # Just cam, in kg.
    mass = 31.04 / 1000  # Whole robot, in kg.
    a_m /= 1000  # Convert acceleration from mm/s^2 into m/s^2.
    force, fig, ax = plot_force(s_m, mass, a_m, theta, motor_rpms)
    figs.append(fig)

    # Calculate torque
    v_m /= 1000  # Convert to m/s
    radius = (cam_shaft_diam / 2) / 1000  # Convert to m.
    fig = plot_torque(s_m, force, v_m, radius, theta, mass, motor_rpms)
    figs.append(fig)

    pdf = matplotlib.backends.backend_pdf.PdfPages(f"{curve_name}.pdf")
    for fig in figs:  ## will open an empty extra figure :(
        pdf.savefig(fig)
    pdf.close()


def main():
    plt.rcParams.update({"font.size": 11})

    global curve_name
    curves = [
        ["Cycloidal", cam_utils.generate_symmetrical_cycloid_svaj],
        ["Sine Squared", cam_utils.generate_sin_squared_svaj],
        ["Polynomial", cam_utils.generate_polynomial_svaj],
    ]

    for curve in curves:
        curve_name = curve[0]
        s, v, a, j, theta = curve[1]()
        calc_cam(s, v, a, j, theta)


if __name__ == "__main__":
    main()
