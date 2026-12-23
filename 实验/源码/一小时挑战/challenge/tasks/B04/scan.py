import math

def simulate(kind, group, steps):
    # Driven oscillator with nonlinear restoring force and quadratic drag
    x, v = group / 1000, 0.
    k, drag = 1.0 + kind * .25, .01 * kind
    omega = .009 + group * .00002
    energy = 0.
    for i in range(steps):
        v += .01 * (math.sin(i * omega) - k*x - .12*x*x*x - drag*v*abs(v))
        x += .01 * v
        energy += v*v
    return [x, v, energy / steps]
