# Happy Puppet (Phase 1)

Minimal, deterministic engine work to validate time progression and one puppet changing state.

## Phase 1 goals
- Deterministic time advancement.
- Exactly one puppet with visible state changes.
- Text output showing time and puppet state.

## Repo layout
- `happy_puppet/engine`: pure Python game logic (no UI dependencies).
- `happy_puppet/adapters`: base adapter interfaces (unused in Phase 1).
- `notebooks/00_setup.ipynb`: setup instructions.
- `notebooks/01_vertical_slice_night1.ipynb`: text-only Phase 1 demo.

## Tests
- `pytest -q` runs the determinism test only.
