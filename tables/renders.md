<!-- GENERATED from the paper's sources; edit those, not this file. -->
# The renders and their generators

Every file the public tree generates, never typed or drawn: the values, each table the paper sets, the figures and the
validator's report. Each is listed with the name the paper gives it where it has one, the function that writes it and
what that function takes in. The paper points here for each render's file and generator. `make generate` writes them all,
and `make check` regenerates each and compares it with the file, writing nothing.

| In the paper | File | Generator | Takes in |
| --- | --- | --- | --- |
|  | paper/generated/values.json, paper/generated/values.tex | src/ct/values.py, values | the constructions in it |
| Table III | tables/table-displays.tex | tables/__init__.py, displays_table | claims/claims.yaml, labels/labels.yaml |
|  | tables/audits.md | tables/__init__.py, finiteness_table | claims/claims.yaml |
|  | tables/audits.md | tables/__init__.py, aboutness_table | claims/claims.yaml |
|  | README.md | tables/__init__.py, answers_table | claims/claims.yaml, claims/theories.yaml |
| Table I | tables/table-gallery.tex | tables/__init__.py, gallery_table | tables/gallery.yaml |
|  | tables/gallery.md | tables/__init__.py, ledger_table | tables/gallery.yaml |
| Table II | tables/table-literatures.tex | tables/__init__.py, literatures_table | tables/literatures.yaml |
|  | tables/literatures.md | tables/__init__.py, instances_table | tables/literatures.yaml |
|  | tables/differencing.md | tables/__init__.py, differencing_table | tables/differencing.yaml |
|  | tables/crossings.md | tables/__init__.py, crossings_table | src/ct/values.py, labels/labels.yaml |
|  | README.md | src/repokit/equations.py, table | the keys the functions carry, proofs/checks/, tests/ |
|  | tables/renders.md | tables/__init__.py, renders_table | tables/__init__.py, figures/__init__.py |
|  | paper/generated/displays.tex | tables/__init__.py, displays_tex | claims/claims.yaml, claims/predictions.yaml, labels/labels.yaml |
| Figure 1 | figures/cones-relays.tex | figures/__init__.py, cones_relays | src/ct/values.py |
| Figure 2 | figures/two-cuts.tex | figures/__init__.py, two_cuts | src/ct/values.py |
| Figure 3 | figures/two-cuts-lattice.tex | figures/__init__.py, lattice | src/ct/values.py |
|  | disclosure/account.md | disclosure/__init__.py, build | claims/, labels/labels.yaml, proofs/lean/ |
|  | disclosure/reality.md | disclosure/__init__.py, build | claims/, labels/labels.yaml, proofs/lean/ |
|  | disclosure/selection.md | disclosure/__init__.py, build | claims/, labels/labels.yaml, proofs/lean/ |
|  | validator/report.md | validator/__main__.py | claims/, labels/, disclosure/ and the paper |

