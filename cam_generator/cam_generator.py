import numpy as np
import matplotlib.pyplot as plt
import cam_utils, plot_utils


curve_name = ""


def map_svaj(s, v, a, j, theta, stroke_length, motor_rpms, cam_shaft_diam):
    s_m, v_m, a_m, j_m, theta_m = cam_utils.map_svaj_onto_cam(
        s, v, a, j, theta, stroke_length, motor_rpms, cam_shaft_diam
    )
    plot_utils.plot_mapped_svaj(
        s_m, v_m, a_m, j_m, theta, stroke_length, cam_shaft_diam, motor_rpms, curve_name
    )
    plt.savefig(
        f"{curve_name}_cam_path_mapped.pdf", dpi=300, format="pdf", bbox_inches="tight"
    )

    return s_m, v_m, a_m, j_m, theta_m


def create_fusion_csv(name, x, y):
    # Put data into csv format.
    csv_data = np.transpose([x, y])

    # Divide by 10 - Fusion CSV plugin uses cm, weirdly.
    csv_data = np.divide(csv_data, 10)

    # Save to file
    np.savetxt(f"{name}.csv", csv_data, fmt="%f", delimiter=",")


def plot_force(mass, acc, theta, motor_rpms):

    force_reqs = mass * acc  # F=ma. a classic.

    fig, ax = plt.subplots(figsize=(10, 2))
    plot_utils.plot_rpms_lines_table(
        ax,
        theta,
        force_reqs,
        "Force (N)",
        f"Force Requirements of {curve_name} Cam ({mass:.2f}kg Mass)",
        motor_rpms,
        "Max Force",
    )
    ax.set_xlabel("Cam Angle (normalised)")
    ax.set_xlim([0, 1])
    plt.savefig(
        f"{curve_name}_cam_force.pdf", dpi=300, format="pdf", bbox_inches="tight"
    )

    return force_reqs


def plot_torque(force, v, radius, theta, mass, motor_rpms):
    # Plot torque for each RPM
    torque = force * v * radius  # Currently in N·m
    torque = torque * (1000 / 9.81)  # Convert N·m to kg·mm

    fig, ax = plt.subplots(figsize=(10, 2))
    plot_utils.plot_rpms_lines_table(
        ax,
        theta,
        torque,
        "Torque (N·m)",
        f"Torque Requirements of {curve_name} Cam ({mass:.2f}kg Mass)",
        motor_rpms,
        "Max Force",
    )
    ax.set_xlabel("Cam Angle (normalised)")
    ax.set_xlim([0, 1])
    plt.savefig(
        f"{curve_name}_cam_torque.pdf", dpi=300, format="pdf", bbox_inches="tight"
    )


def main():
    plt.rcParams.update({"font.size": 11})

    global curve_name
    curve_name = "Polynomial"

    # s, v, a, j, theta = cam_utils.generate_symmetrical_cycloid_svaj()
    # s, v, a, j, theta = cam_utils.generate_sin_squared_svaj()
    s, v, a, j, theta = cam_utils.generate_polynomial_svaj()

    plot_utils.plot_simple_svaj(s, v, a, j, theta, curve_name)
    plt.savefig(
        f"{curve_name}_cam_path.pdf",
        dpi=300,
        format="pdf",
        bbox_inches="tight",
        transparent=True,
    )

    # Map to cam.
    stroke_length = 3  # mm
    cam_shaft_diam = 5  # mm
    motor_rpms = [2200, 1750, 420, 220]
    s_m, v_m, a_m, j_m, theta_m = map_svaj(
        s, v, a, j, theta, stroke_length, motor_rpms, cam_shaft_diam
    )

    # Export cam points.
    create_fusion_csv(f"{curve_name}_cam_path", theta_m, s_m)

    # Plot force requirements.
    # mass = 3.94 / 1000  # Just cam, in kg.
    mass = 39.81 / 1000  # Whole robot, in kg.
    a_m /= 1000  # Convert acceleration from mm/s^2 into m/s^2.
    force = plot_force(mass, a_m, theta, motor_rpms)

    # Calculate torque
    v_m /= 1000  # Convert to m/s
    radius = (cam_shaft_diam / 2) / 100  # Convert to m.
    plot_torque(force, v_m, radius, theta, mass, motor_rpms)

    # plt.show()


if __name__ == "__main__":
    main()
