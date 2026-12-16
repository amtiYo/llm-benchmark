"""Motion of the aerodynamic and marine trim assemblies in InstrumentPoses.h."""

from instrument_stage import frame, swing, unit

RIG = ("trim_link", "trim_wing", "trim_hinge", "trim_tab", "trim_duct", "trim_vane")
JACKAL = (-2.064, 0., 1.381)
ARM = 0.239
MANTA = (-3.148, 1.186, 0.232)
KITE = (0.756, 3.05, 1.310)


def asset(name, level):
    return name + (f"_lod{level}" if level else "")


def articulate(st):
    turn = swing(st.steer)
    pitch = swing(st.pitch / 18.)
    speed = abs(st.speed)
    if st.kind == 0:
        t = unit((speed - 3.8) / 30.4)
        lift = t*t*(3.-2.*t)
        flap = -2.75-lift*(5.5 + 14.*abs(turn) + 12.*max(0., -pitch))
        link = frame(*JACKAL, tilt=24.+56.*lift)
        yield "trim_link", link
        yield "trim_wing", frame(*((link @ frame(ARM))[:3, 3]), tilt=flap)
    elif st.kind == 1:
        yield "trim_hinge", frame()
        load = unit(speed / 40.)
        for side in (-1, 1):
            tilt = 3.5 + load*(13. + 13.*turn*side - 4.5*pitch)
            yield "trim_tab", frame(MANTA[0], side*MANTA[1], MANTA[2], tilt=tilt)
    elif st.kind == 2:
        yield "trim_duct", frame()
        flow = swing(st.speed / 58.)
        trim = swing(st.climb / 18.) - pitch
        for side in (-1, 1):
            lateral = -23.5*flow + 11.5*side*turn
            for axle in (-1, 1):
                tilt = lateral + axle*(3.25 + 4.*trim)
                yield "trim_vane", frame(axle*KITE[0], side*KITE[1], KITE[2], tilt=tilt)


def parts(st, range_sq=0.):
    """The final 24 metres ease the profiles inside the hull before culling."""
    if range_sq >= 110.**2:
        return
    if range_sq <= 86.**2:
        yield from articulate(st)
        return
    u = (110.**2-range_sq)/(110.**2-86.**2)
    fraction = max(0.0001, u*u*(3.-2.*u))
    for key, full_pose in articulate(st):
        # A following component can still depend on this unscaled pivot.
        pose = full_pose.copy()
        if st.kind == 2:
            # Keep each lift carriage at its correct ring radius. Pull
            # the spindle up into the lip and compress the exposed foil.
            if key == "trim_vane":
                pose[:3, 0] *= fraction
            pose[:3, 2] *= fraction
            pose[2, 3] = 1.695 + (pose[2, 3]-1.695)*fraction
        else:
            home = (-2.048, 0., 1.278) if st.kind == 0 else (-2.98, 0., 0.217)
            pose[:3, :3] *= fraction
            pose[:3, 3] = home + (pose[:3, 3]-home)*fraction
        yield key, pose
