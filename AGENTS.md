# Hackathon agent guidance

For robot failure investigation, RL comparison, curriculum selection, or
post-run experiment planning, read and follow
`skills/robot-learning-scientist/SKILL.md` and its experiment contract.

Keep the platform roles distinct:

- Alloy is the robot mission-data and investigation layer.
- Antioch runs cloud simulation, training, replay, and evaluation.
- Isaac Sim / Isaac Lab provide physics and RL environments.
- The supplied SO-101 or other robot is the embodiment, not Alloy itself.

Do not command physical hardware from the simulation workflow. Any hardware
step requires explicit user authorization, calibration, conservative limits,
and an accessible emergency stop.
