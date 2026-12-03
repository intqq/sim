"""Short supplementary checks for Task 1 questions 7, 9 and 10.

Runs with the same Model B XML. These are diagnostic tests, not part of the
four-integrator/time-step matrix.
"""
import mujoco
import numpy as np


def point(model, data, name, local_x):
    bid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, name)
    return data.xpos[bid] + data.xmat[bid].reshape(3, 3) @ np.array([local_x, 0.0, 0.0])


def run_case(dt=5e-4, kv=10.0, perturb=0.0, disable_loop=False, duration=2.0):
    model = mujoco.MjModel.from_xml_path("model/model_b.xml")
    model.opt.timestep = dt
    model.opt.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    model.actuator_gainprm[0, 0] = kv

    data = mujoco.MjData(model)
    if disable_loop:
        # Equality activation is runtime state stored in MjData, not MjModel.
        data.eq_active[0] = 0

    data.ctrl[0] = 1.0
    data.qpos[0] += perturb
    mujoco.mj_forward(model, data)

    max_closure = 0.0
    p0 = point(model, data, "coupler", 0.5)
    max_p_deviation = 0.0
    steps = round(duration / dt)

    for _ in range(steps):
        mujoco.mj_step(model, data)
        c1 = point(model, data, "coupler", 0.25)
        c2 = point(model, data, "rocker", 0.25)
        p = point(model, data, "coupler", 0.5)
        max_closure = max(max_closure, float(np.linalg.norm(c1 - c2)))
        max_p_deviation = max(max_p_deviation, float(np.linalg.norm(p - p0)))
        if not np.isfinite(data.qpos).all() or not np.isfinite(data.qvel).all():
            break

    return data.time, max_closure, max_p_deviation, float(data.qvel[0])


def main():
    print("Q7 — DELIBERATELY DISABLED LOOP CLOSURE (2 s)")
    t, closure, pdev, velocity = run_case(disable_loop=True)
    print(f"elapsed={t:.4f} s, max C-point separation={closure:.6e} m, "
          f"P displacement={pdev:.6e} m, crank velocity={velocity:.6f} rad/s")

    print("\nQ9 — INITIAL CRANK-ANGLE PERTURBATION (2 s; implicitfast, dt=5e-4)")
    for delta in (0.0, 1e-4, 1e-3):
        t, closure, pdev, velocity = run_case(perturb=delta)
        print(f"delta_phi={delta:.1e} rad, max closure={closure:.6e} m, "
              f"max P displacement from perturbed start={pdev:.6e} m, "
              f"final crank velocity={velocity:.6f} rad/s")

    print("\nQ10 — VELOCITY-ACTUATOR GAIN SENSITIVITY (2 s; dt=5e-4)")
    for kv in (5.0, 10.0, 20.0):
        t, closure, pdev, velocity = run_case(kv=kv)
        print(f"kv={kv:.1f} N m s/rad, max closure={closure:.6e} m, "
              f"P displacement={pdev:.6e} m, final crank velocity={velocity:.6f} rad/s")


if __name__ == "__main__":
    main()
