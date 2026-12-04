"""Replay captured position commands through physics and export actual state."""

import antioch

from so101.recording import KEYS, command_at, dof_indices, from_sim, load_recording, to_sim, write_row

DT = 1 / 120


@antioch.scenario(
    tags=["so101", "replay"],
    capture=False,
    config=antioch.SimulationConfig(physics_dt=DT, render_dt=DT),
)
def so101_replay(
    run: antioch.ScenarioRun,
    recording: str = antioch.param("session.jsonl", description="Recording in the remote project"),
    robot_asset: str = "robots/so101-follower",
    robot_version: str = "v2",
    tail_seconds: float = antioch.param(0.25, ge=0, le=5),
) -> None:
    import hashlib
    import math
    from pathlib import Path

    import numpy as np
    from isaacsim.core.experimental.prims import Articulation
    from pxr import Usd, UsdLux, UsdPhysics

    trace = load_recording(recording)
    if trace.duration > 600:
        raise ValueError("recording exceeds the 600 second limit")
    world = antioch.world()
    stage = antioch.stage()
    world.scene.add_ground_plane(z_position=0.0)
    UsdLux.DomeLight.Define(stage, "/World/dome").CreateIntensityAttr(1500)
    antioch.load_asset(robot_asset, prim_path="/World/so101", version=robot_version)
    world.reset()
    roots = [
        str(prim.GetPath())
        for prim in Usd.PrimRange(stage.GetPrimAtPath("/World/so101"))
        if prim.HasAPI(UsdPhysics.ArticulationRootAPI)
    ]
    if len(roots) != 1:
        raise ValueError(f"expected one SO-101 articulation root, found {roots}")
    robot = Articulation(roots[0])
    indices = dof_indices(list(robot.dof_names))
    lower, upper = (values.numpy()[0, indices].tolist() for values in robot.get_dof_limits())
    initial = to_sim(trace.header["initial_observation"], lower, upper)
    for sample in trace.samples:
        to_sim(sample["command"], lower, upper)

    robot.set_dof_positions([initial], dof_indices=indices)
    robot.set_dof_velocities(np.zeros((1, len(indices))), dof_indices=indices)
    robot.set_dof_position_targets([initial], dof_indices=indices)

    output = Path("outputs/sim-state.jsonl")
    output.parent.mkdir(parents=True, exist_ok=True)
    steps = math.ceil((trace.duration + tail_seconds) / DT)
    index = -1
    with output.open("w") as file:
        write_row(
            file,
            {
                "type": "header",
                "format": "so101-sim-state-v1",
                "keys": list(KEYS),
                "source": trace.header["metadata"]["source"],
                "recording_sha256": hashlib.sha256(Path(recording).read_bytes()).hexdigest(),
                "asset": robot_asset,
                "asset_version": robot_version,
                "physics_dt_s": DT,
            },
        )

        def save(t: float, applied_at: float, command_index: int, target: list[float]) -> None:
            positions = robot.get_dof_positions().numpy()[0, indices].tolist()
            velocities = robot.get_dof_velocities().numpy()[0, indices].tolist()
            write_row(
                file,
                {
                    "type": "state",
                    "sim_t_s": t,
                    "target_applied_at_s": applied_at,
                    "command_index": command_index,
                    "target_rad": target,
                    "position_rad": positions,
                    "velocity_rad_s": velocities,
                    "observation": from_sim(positions, lower, upper),
                },
            )

        save(0.0, 0.0, -1, initial)
        for tick in range(steps):
            run.raise_if_cancelled()
            t = tick * DT
            command, index = command_at(trace, t, index)
            target = to_sim(command, lower, upper)
            robot.set_dof_position_targets([target], dof_indices=indices)
            world.step(render=False)
            save((tick + 1) * DT, t, index, target)
        write_row(file, {"type": "end", "states": steps + 1})

    run.add_artifact(recording, name="input-recording.jsonl")
    run.add_artifact(output, description="Measured simulated joint states and targets")
    run.add_results(
        {
            "input_source": trace.header["metadata"]["source"],
            "input_samples": len(trace.samples),
            "states": steps + 1,
            "simulated_seconds": steps * DT,
        }
    )
    run.check("all commands reached the scheduler", index == len(trace.samples) - 1)
