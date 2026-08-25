# Contributing to Zturn Ternary Lab

The core rule: **semantics first, implementation second**.

When adding a feature:

1. Define the semantic behavior in `src/core`.
2. Add tests before or alongside the implementation.
3. Keep UI code dependent on the core, never the other way around.
4. Do not add model-specific instructions to the Bead ISA without an explicit architecture decision.
5. Keep the simulator deterministic and browser-only whenever possible.

## Pull request checklist

- [ ] Core semantics are documented.
- [ ] Tests cover the new behavior.
- [ ] No UI-only logic was added to the simulation core.
- [ ] No third-party source was copied without reviewing its license.
- [ ] README/docs were updated when the public contract changed.
