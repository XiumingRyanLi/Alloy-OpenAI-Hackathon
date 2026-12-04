# Validation record

Local validation for this branch:

- Python unit tests: 4 passed.
- Ruff: passed.
- Antioch discovery: four scenarios collected.
- Generated `antioch.yaml` remains local and ignored.

The SO-101 scenario implementations were first exercised from the Alloy starter checkout against
Antioch SDK `0.5.748`, Isaac Sim `6.0.1`, and `robots/so101-follower@v2`:

| Check | Antioch run | Result |
| --- | --- | --- |
| Falling-cube physics | `e8e315e582054ebda51ac2a3ee791c8c` | Passed |
| SO-101 trajectory replay | `084a72f3f9254f11b4dfa2717445070a` | Passed; 632 measured states |
| SO-101 rendered motion | `47af29078f5949aaaa2e5564e26b407a` | Passed; 60-frame GIF |

These runs validate the cloud execution path and asset loading. They do not validate the eventual
hackathon task, a trained policy, physical calibration, or sim-to-real transfer.
