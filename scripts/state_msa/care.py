import caretta.multiple_alignment as ma
_original = ma.get_mean_weights
def scalar_weights(w1,w2,a1,a2):
    return _original(w1.reshape(len(w1)),w2.reshape(len(w2)),a1,a2)
ma.get_mean_weights = scalar_weights
import sys
from caretta.multiple_alignment import StructureMultiple
def align(files):
 m=StructureMultiple.align_from_pdb_files(files,output_folder='out',num_threads=1)
 m.write_alignment('c.fa')
if __name__=='__main__':align(sys.argv[1:])
