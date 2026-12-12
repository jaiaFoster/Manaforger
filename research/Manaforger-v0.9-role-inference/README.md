# v0.9 role inference — provisional ruling percentages

Annotation for creator review, not canon. Nothing in the library, the original SVGs or earlier outputs was changed.

The creator asked (2026-12-12) for the role and layout of every binary recipe to be inferred, with a **ruling percentage** per parent: the higher-weighted parent rules the layout (scaffold), and the creator reviews the list.

## Files

- `inferred_roles.csv`: one row per recipe (104). Columns: ruling % for each parent, proposed scaffold and modifier, proposed layout mode, confidence, basis, and the raw evidence. Every row is `PROVISIONAL - awaiting creator review`.
- `sealed_test_set.txt`: 6 of the 20 creator-reviewed cases sealed as a final test (Cube, Darkness, Energy, Mold, Power, Sun), drawn with seed 20261212.
- `infer_roles.py`: the slow measurement step (about 15 min on 2 CPUs). `python infer_roles.py` writes `measurements.json`; `python infer_roles.py --parent-nulls` writes `parent_nulls.json`.
- `finalize.py`: the fast rule step that turns the measurements into `inferred_roles.csv`. Edit its rules and rerun.

## How the ruling % is set

| Case | Rule | Rows |
|---|---|---:|
| Creator named roles (scaffold, modifier, …) | Creator role weights only (scaffold 0.8, trajectory 0.65, inherited/source motif 0.5, unspecified 0.35, temporal axis 0.3, boundary modifier 0.25, modifier 0.2, modifier-only 0.1), normalised to 100% | 11 |
| Same parent twice (Revoke, Control, Mold, Stagnancy, Copy, Earth) | 100% that parent; mode = transform (self) | 6 |
| Everything else | 0.7 × ink share + 0.3 × logistic(0.5 × (zA − zB)) | 87 |

- **Ink share** = parent A's skeleton length ÷ (A + B). The bigger, more complex parent is proposed as scaffold.
- **z** = how well the parent can be found in the hand-drawn child (best uniform scale, mirror and translation; mean exp(−distance ÷ 5 px) over the parent's skeleton), standardised against how well that same parent fits 15 random non-child runes.
- **Mode**: taken from the creator notes for the 20 reviewed cases. For the rest it is a heuristic from the ruling ratio (small modifier → inset/attach; moderate → juxtapose/stack; balanced → superimpose) and is labelled `[heuristic]`.
- **Confidence**: margin between the two parents; high ≥ 40 points, medium ≥ 15, low below that. Result: 7 high, 30 medium, 61 low, 6 n/a.

## Validation and findings

Checked against the 8 reviewed cases where the creator named a scaffold (Death, Heat, Darkness, Grow, Direction, Cube, Ego, This):

| Signal | Agrees with creator's scaffold |
|---|---:|
| Shape containment vs a random-rune null (first version) | 1 / 8 (picks the simpler parent: simple shapes fit anywhere) |
| Shape containment vs a per-parent null (current) | 4 / 8 (chance) |
| More ink = scaffold | 5 / 8 |

**Main finding:** under uniform scale, mirror and translation, the hand-drawn children do not measurably contain their parents. The median per-parent z is 0.12, and only 10% of parents reach z > 1.5. The creator redraws and restylises parents rather than copying them, which matches v0.5–v0.7 (direct-parent top-10 rates of only 16–22%). Two consequences:

1. A generator that places rigid copies of parent strokes cannot reach the hand-drawn children. Inheritance has to come from transformed motifs, redrawn in the shared style.
2. Roles are recipe-local, as `AGENTS.md` says. Revoke is a modifier in Death and Darkness but inherited geometry in Reverse; Change is an operator in Cube but inherited geometry in Grow. Do not assign roles per rune.

These percentages are a starting point for the creator's review, with low confidence for most rows. They read the hand-drawn child, so under the approved protocol they may only be used for fitting while that rune is held out.
