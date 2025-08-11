import matplotlib.pyplot as plt
import numpy as np
from blume.table import table


class Cam:

    def __init__(self, s, v, a, j, theta, curve_name):
        self.s = s
        self.v = v
        self.a = a
        self.j = j
        self.theta = theta
        self.curve_name = curve_name

    def set_props(self, front_mass, back_mass, stroke_length, shaft_diam):
        # Set the physical properties of the cam. ALL IN STANDARD UNITS!
        self.cam_shaft_diam = shaft_diam
        self.front_mass = front_mass
        self.back_mass = back_mass
        self.stroke_length = stroke_length

        circ = shaft_diam * np.pi
        self.theta_mapped = circ * self.theta

    def rpm(self):
        return self.omega * 60 / (2 * np.pi)

    def calc_rpm(self, rpm):
        omega = rpm / 60 * 2 * np.pi  # rad/s
        self.calc_omega(omega)

    def calc_omega(self, omega):
        # Recalculate the cam for a new angular vel.
        self.omega = omega
        self.s_mapped = self.stroke_length * self.s
        self.v_mapped = self.stroke_length * self.v * omega
        self.a_mapped = self.stroke_length * self.a * omega**2
        self.j_mapped = self.stroke_length * self.j * omega**3

    def inertia(self):
        half = len(self.a_mapped) // 2
        front = self.front_mass * self.a_mapped[:half]
        back = self.back_mass * self.a_mapped[half:]
        combined = np.concatenate([front, back])
        return combined

    def torque(self, external_load):
        inertia = self.inertia()
        # e_load = len(inertia) * [external_load]
        # half = int(len(inertia) / 2)
        # e_load = np.concatenate([e_load[:half], np.negative(e_load[half:])])
        torque = (inertia + external_load) * np.divide(self.v_mapped, self.omega)
        torque *= 1000 / 9.81  # Convert to kgmm.
        return torque

    def norm_svaj(self):
        return self.s, self.v, self.a, self.v, self.theta


def sin_squared(theta):
    u = theta * np.pi

    s = np.sin(u) ** 2
    v = 2 * np.pi * np.sin(u) * np.cos(u)
    a = 2 * np.pi**2 * (np.cos(u) ** 2 - np.sin(u) ** 2)
    j = -8 * np.pi**3 * np.sin(u) * np.cos(u)

    return s, v, a, j


def polynomial(theta):
    """Calculate displacement based on normalized angle u."""
    u = theta
    s = 64 * u**3 - 192 * u**4 + 192 * u**5 - 64 * u**6

    # First derivative (velocity with respect to theta)
    v = 192 * u**2 - 768 * u**3 + 960 * u**4 - 384 * u**5

    # Second derivative (acceleration with respect to theta)
    a = 384 * u - 2304 * u**2 + 3840 * u**3 - 1920 * u**4

    # Third derivative (jerk with respect to theta)
    j = 384 - 4608 * u + 11520 * u**2 - 7680 * u**3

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


def generate_symmetrical_cycloid_svaj(N=1000):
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


def generate_sin_squared_svaj():
    theta = np.linspace(0, 1, 10000)
    s, v, a, j = sin_squared(theta)

    return s, v, a, j, theta


def generate_polynomial_svaj():
    theta = np.linspace(0, 1, 10000)
    s, v, a, j = polynomial(theta)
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
