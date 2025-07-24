import matplotlib.pyplot as plt
import numpy as np
from blume.table import table


def polynomial(theta, beta):
    """Calculate displacement based on normalized angle u."""
    u = theta / beta
    s = 64 * u**3 - 192 * u**4 + 192 * u**5 - 64 * u**6

    # First derivative (velocity with respect to theta)
    ds_du = 192 * u**2 - 768 * u**3 + 960 * u**4 - 384 * u**5
    v = ds_du / beta  # chain rule: ds/dθ = ds/du * du/dθ = ds/du * (1/β)

    # Second derivative (acceleration with respect to theta)
    d2s_du2 = 384 * u - 2304 * u**2 + 3840 * u**3 - 1920 * u**4
    a = d2s_du2 / (beta**2)

    # Third derivative (jerk with respect to theta)
    d3s_du3 = 384 - 4608 * u + 11520 * u**2 - 7680 * u**3
    j = d3s_du3 / (beta**3)
    return s, v, a, j


def cycloidal(theta, beta):
    u = theta / beta

    # Position
    s = u - np.sin(2 * np.pi * u) / (2 * np.pi)

    # Velocity
    v = 1 / beta * (1 - np.cos(2 * np.pi * u))

    # Acceleration
    a = 2 * np.pi / beta**2 * np.sin(2 * np.pi * u)

    # Jerk
    j = 4 * np.pi**2 / beta**3 * np.cos(2 * np.pi * u)

    return s, v, a, j


def generate_symmetrical_cycloid(N=1000):
    beta = 0.5
    rise_samples = int(beta * N)
    fall_samples = int(np.ceil((1 - beta) * N))

    theta_rise = np.linspace(0, beta, rise_samples)
    theta_fall = np.linspace(1 - beta, 0, fall_samples)

    s_rise, v_rise, a_rise, j_rise = cycloidal(theta_rise, beta)
    s_fall, v_fall, a_fall, j_fall = cycloidal(theta_fall, 1 - beta)

    theta = np.linspace(0, 1, N)
    s = np.concatenate((s_rise, s_fall))
    v = np.concatenate((v_rise, -v_fall))
    a = np.concatenate((a_rise, a_fall))
    j = np.concatenate((j_rise, -j_fall))

    return s, v, a, j, theta


def map_svaj_onto_cam(s, v, a, j, theta, stroke_length, motor_rpms, cam_shaft_diam):
    # Circumference.
    circ = cam_shaft_diam * np.pi

    # Map the normalised angle round the circumference.
    theta_mapped = circ * theta

    # Turn each motor RPM into ang. vels in radians / second.
    motor_rpms = np.atleast_2d(motor_rpms).T
    omega = motor_rpms / 60 * 2 * np.pi  # rad/s

    # Map the SVAJs onto the stroke length and ang. vels.
    s_mapped = stroke_length * s
    v_mapped = stroke_length * v * omega
    a_mapped = stroke_length * a * omega**2
    j_mapped = stroke_length * j * omega**3

    # Return the mapped variables.
    return s_mapped, v_mapped, a_mapped, j_mapped, theta_mapped
