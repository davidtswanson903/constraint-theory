import CT.Basic
import CT.Orbit
import CT.Relations
import CT.Detector
import CT.Coarsening
import CT.Reach
import CT.Thesis
import CT.Exclusion
import CT.Registerable
import CT.Certify
import CT.Fitted
import CT.Admission
import CT.Budget
import CT.Free
import CT.Sustainable
import CT.Ledger
import CT.Universal
import CT.Owed
import CT.Join
import CT.Selection

/-!
# CT

The theorems and identities the paper displays, stated as its displays state them and proved along the paper's own
steps, each step a lemma and the theorem last; each theorem's docstring names the display's key. Where a display also
projects its structure onto theories, fields or records, the declaration states the structure, and the claim's row
records which words of the display are the construal. Every declaration rests on `propext`, `Classical.choice` and
`Quot.sound` alone. The modules follow the dependency map: `Basic` defines the objects, and a module imports another
that proves claims only when its own claims use them.

* `Basic`: grains, formal theories, properness, crossings and rates, the sole channel, checked pairs.
* `Orbit`, `Relations`: relabelings are classified by kernels, relations included.
* `Detector`: the coarsest invariant partition an outcome factors through.
* `Coarsening`, `Reach`: a description of a description separates no more; the minimal theory of reality.
* `Thesis`, `Exclusion`, `Registerable`, `Certify`, `Fitted`, `Admission`: the thesis and the five consequences.
* `Budget`, `Free`, `Sustainable`, `Ledger`, `Universal`: holds, their cost and the carriers.
* `Owed`, `Join`: what the thesis obliges.
* `Selection`: the minimal theory of selection.
-/
