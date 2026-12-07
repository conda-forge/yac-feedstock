"""Compute 1st-order conservative weights between two small lon-lat grids and write them to a NetCDF weight file.
Fails (YAC aborts in write_to_file) when YAC is built without NetCDF."""
import os, tempfile
# Let mpi4py own MPI's lifetime: with yac.core alone, YAC 3.22.x finalizes MPI twice at exit
# ("Attempting to use an MPI routine (internal_Finalize) ... after finalizing MPICH") and the
# interpreter exits with status 1, independent of NetCDF.
from mpi4py import MPI  # noqa: F401
import numpy as np
from yac.core import BasicGrid, InterpField, InterpolationStack, compute_weights, yac_location

src = BasicGrid.reg_2d_new("src", np.radians(np.arange(0.0, 360.0, 30.0)), np.radians(np.arange(-90.0, 91.0, 30.0)),
                           cyclic=[True, False])
tgt = BasicGrid.reg_2d_new("tgt", np.radians(np.arange(0.0, 360.0, 20.0)), np.radians(np.arange(-90.0, 91.0, 20.0)),
                           cyclic=[True, False])
stack = InterpolationStack()
stack.add_conservative(order=1, enforced_conserv=False, partial_coverage=False,
                       normalisation="YAC_INTERP_CONSERV_DESTAREA")
weights = compute_weights(stack, InterpField(src.add_coordinates(yac_location.YAC_LOC_CELL)),
                          InterpField(tgt.add_coordinates(yac_location.YAC_LOC_CELL)))
path = os.path.join(tempfile.mkdtemp(), "weights.nc")
weights.write_to_file(path, "src", "tgt")
with open(path, "rb") as f:
    magic = f.read(4)
assert magic in (b"CDF\x01", b"CDF\x02", b"CDF\x05", b"\x89HDF"), magic
print("wrote", path, os.path.getsize(path), "bytes")
