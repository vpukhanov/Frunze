"""Lossless face-loop reader shared by Blender and the outdoor lighting pass."""
import gzip
import struct

import numpy as np


def mesh_loops(path,keep=None):
    with gzip.open(path) as f:
        while header:=f.read(12):
            size,n,indices=struct.unpack('<III',header)
            key=int(f.read(size))
            def data(t,dim,count=n):
                return np.frombuffer(f.read(count*dim*np.dtype(t).itemsize),dtype=t).reshape(-1,dim)
            p,uv,col,no,tri=data('<f',3),data('<f',2),data('B',4),data('b',3),data('<I',3,indices//3)
            if keep is not None and key not in keep:continue
            # Blender exports face loops, then tessellates each face in order.
            end=np.maximum.accumulate(tri.max(1))
            starts=np.r_[0,np.flatnonzero(tri[1:].min(1)>end[:-1])+1,len(tri)]
            offsets=np.r_[0,end[starts[1:]-1]+1]
            assert np.all(offsets[1:]-offsets[:-1]>=3)
            assert offsets[-1]==n and np.array_equal(np.diff(starts),np.diff(offsets)-2)
            yield key,p,uv,col,no,offsets,starts,tri
