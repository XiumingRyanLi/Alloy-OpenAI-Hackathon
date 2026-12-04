"""Render a short, self-contained SO-101 motion demo."""

import antioch

from so101.recording import KEYS, dof_indices, to_sim


@antioch.scenario(
    tags=["so101", "visual"],
    capture=False,
    config=antioch.SimulationConfig(
        physics_dt=1 / 120,
        render_dt=1 / 120,
        viewport_updates=True,
    ),
)
def so101_visual_demo(
    run: antioch.ScenarioRun,
    robot_asset: str = "robots/so101-follower",
    robot_version: str = "v2",
) -> None:
    """Move all six joints through physics and export a compact animated preview."""
    import math
    from pathlib import Path

    import numpy as np
    from isaacsim.core.experimental.prims import Articulation
    from isaacsim.core.utils.viewports import set_camera_view
    from PIL import Image
    from pxr import Usd, UsdLux, UsdPhysics

    world = antioch.world()
    stage = antioch.stage()
    world.scene.add_ground_plane(z_position=0.0)
    UsdLux.DomeLight.Define(stage, "/World/Light").CreateIntensityAttr(1200)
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
    neutral_command = {**dict.fromkeys(KEYS, 0.0), "gripper.pos": 30.0}
    neutral = to_sim(neutral_command, lower, upper)
    robot.set_dof_positions([neutral], dof_indices=indices)
    robot.set_dof_velocities(np.zeros((1, len(indices))), dof_indices=indices)
    robot.set_dof_position_targets([neutral], dof_indices=indices)

    set_camera_view(eye=[0.62, -0.55, 0.42], target=[0.08, 0.0, 0.15])
    antioch.capture_viewport()

    frames = []
    measured = []
    ticks = 480
    capture_every = 8
    for tick in range(ticks):
        run.raise_if_cancelled()
        phase = 2 * math.pi * tick / ticks
        command = {
            "shoulder_pan.pos": 24.0 * math.sin(phase),
            "shoulder_lift.pos": 18.0 * math.sin(phase - 0.35),
            "elbow_flex.pos": 22.0 * math.sin(phase + 0.55),
            "wrist_flex.pos": 16.0 * math.sin(2 * phase),
            "wrist_roll.pos": 28.0 * math.sin(phase - 0.8),
            "gripper.pos": 42.5 + 17.5 * math.sin(phase),
        }
        target = to_sim(command, lower, upper)
        robot.set_dof_position_targets([target], dof_indices=indices)
        world.step(render=True)
        measured.append(robot.get_dof_positions().numpy()[0, indices].tolist())

        if tick % capture_every == 0:
            frame = antioch.capture_viewport()
            if frame is not None:
                rgb = np.asarray(frame)[..., :3]
                if rgb.ndim == 3 and rgb.size and float(rgb.std()) > 5:
                    image = Image.fromarray(rgb.astype("uint8"))
                    image.thumbnail((640, 480), Image.Resampling.LANCZOS)
                    frames.append(image.copy())

    output = Path("outputs/visual-demo")
    output.mkdir(parents=True, exist_ok=True)
    trajectory = np.asarray(measured)
    np.save(output / "trajectory.npy", trajectory)
    run.add_artifact(output / "trajectory.npy", description="Measured simulated joint trajectory")
    run.check("six named joints available", len(indices) == 6)
    run.check("finite measured trajectory", bool(np.isfinite(trajectory).all()))
    run.check("robot moved through physics", float(np.ptp(trajectory[:, :5], axis=0).max()) > 0.2)
    run.check("rendered animation frames", len(frames) >= 30)
    if frames:
        preview = output / "so101-motion.gif"
        frames[0].save(
            preview,
            save_all=True,
            append_images=frames[1:],
            duration=67,
            loop=0,
            optimize=False,
        )
        run.add_artifact(preview, description="Isaac-rendered SO-101 motion preview")

    run.add_results(
        {
            "simulated_seconds": ticks / 120,
            "rendered_frames": len(frames),
            "preview_fps": 120 / capture_every,
            "asset": robot_asset,
            "asset_version": robot_version,
        }
    )
