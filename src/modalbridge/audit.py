"""Explicit physical coordinate and global assignment ambiguity diagnostics."""
import numpy as np
from .core import match_modes


def coordinate_overlap_audit(ids_a,coordinates_a,ids_b,coordinates_b,tolerance=1e-6):
    """Audit common named points; never assume equal labels imply equal locations.

    Units must agree and be explicitly documented by the caller.
    This is translation/rotation *agnostic*: coordinates must already be registered.
    Returns a table-like list with distances in the supplied coordinate units.
    """
    ia=list(ids_a);ib=list(ids_b)
    a=np.asarray(coordinates_a,float);b=np.asarray(coordinates_b,float)
    if (len(set(ia))!=len(ia) or len(set(ib))!=len(ib) or a.ndim!=2 or b.ndim!=2
        or a.shape[0]!=len(ia) or b.shape[0]!=len(ib) or a.shape[1]!=b.shape[1]
        or not np.isfinite(a).all() or not np.isfinite(b).all() or tolerance<0):
        raise ValueError("unique labels, finite aligned coordinates and nonnegative tolerance required")
    da={k:i for i,k in enumerate(ia)};db={k:i for i,k in enumerate(ib)}
    out=[]
    for key in sorted(set(ia)&set(ib),key=str):
        distance=float(np.linalg.norm(a[da[key]]-b[db[key]]))
        out.append({"id":key,"coordinate_distance":distance,"accepted":bool(distance<=tolerance)})
    return out


def global_assignment_margins(reference,candidate,**match_kwargs):
    """Return exact alternative assignment gaps from the shared solver.

    Infeasible alternatives remain +inf in this numerical diagnostic API.
    Core JSON-compatible records use None instead.
    """
    pairs=match_modes(reference,candidate,**match_kwargs)["pairs"]
    return [{"reference":p["reference"],"candidate":p["candidate"],
             "global_gap":float("inf") if p["alternative_cost_gap"] is None else p["alternative_cost_gap"]}
            for p in pairs]
