"""The paper's package. Its root is here; each part lives in the public tree's folder named for what it holds:
`ct.lattice` in `lattice/` (partitions, holds, groups, reach and the census), `ct.labels` in `labels/` (the labels
table and the forms), `ct.validator` in `validator/` (the disclosure's checks), `ct.tables` in `tables/` (the
generated tables and the records of received words they render), `ct.figures` in `figures/` (the generated
figures) and `ct.disclosure` in `disclosure/` (the disclosures rendered from the claim graph); `ct.values`, here, holds the paper's small constructions and computes every number the tables and figures
print. The root's path takes the public tree's top as well, so each part is found in its folder whether the package is
installed or run from the tree with only `src/` on the path."""
import pathlib

_TREE = pathlib.Path(__file__).resolve().parents[2]
if (_TREE / "lattice" / "__init__.py").is_file():
    __path__.append(str(_TREE))
