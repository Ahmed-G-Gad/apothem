# Passing fixtures for plan-suite-structure-grep

Each folder here holds a suite the validator must pass. A suite is stored as a
bare folder, not under `.apothem/plans/`, because a plans tree inside the
repository fails `no-global-plans-grep`; the tests copy it into a temporary
project's `.apothem/plans/` before running the validator.

| Folder | What it proves |
|---|---|
| `research-suite/demo-study/` | A research suite whose `_spec/` holds `mission.md` and `research-spec.md` and no `spec.md` passes, and its `_inputs/` and `_outputs/` hold files of any type. |

To run the validator on it by hand, copy `research-suite/demo-study/` to
`<scratch-project>/.apothem/plans/demo-study/`, then run:

```text
python -m apothem.conformity.gate --check plan-suite-structure --strict <scratch-project>
```
