import java.nio.file.*;
import java.io.*;
import java.util.*;
import org.transept.io.ThreeLineTopologyReader;
import org.transept.structure.StructureLoader;
import org.transept.structure.MappingPolicy;
import org.transept.structure.MappingStatus;
public class VerifyStateInputs {
    public static void main(String[] args) throws Exception {
        Path root=Path.of(args[0]), out=Path.of(args[1]);
        var reader=new ThreeLineTopologyReader();
        var loader=new StructureLoader(MappingPolicy.VERIFIED);
        int count=0, panels=0;
        try(var w=Files.newBufferedWriter(out)) {
            w.write("state,panel,id,status,identity,coverage,sequence_length,matrix_rows\n");
            for(String state:List.of("active","inactive")) {
                Path data=root.resolve(state);
                try(var files=Files.list(data.resolve("sequences/tmregions"))) {
                    for(Path tm:files.sorted().toList()) {
                        String panel=tm.getFileName().toString().replace("_predicted_topologies.3line","");
                        var proteins=reader.read(tm);panels++;
                        var structs=loader.load(proteins,data.resolve("distances").resolve(panel),Optional.of(data.resolve("alphafold_pdb").resolve(panel)));
                        if(structs.usableCount()!=proteins.size()) throw new IllegalStateException("Unusable: "+panel+" "+state+" "+structs.mappings());
                        for(int n=0;n<proteins.size();n++) {
                            var protein=proteins.get(n);var map=structs.mapping(n);
                            var d=structs.distances(n).orElseThrow();
                            if(map.identity()!=1.0||map.coverage()!=1.0 || d.length!=protein.length() || map.status()!=MappingStatus.NUMBERED)
                                throw new IllegalStateException("Inexact mapping "+state+" "+panel+" "+protein.id()+" "+map);
                            for(int k=0;k<protein.length();k++) if(structs.structureIndex(n,k)!=k)throw new IllegalStateException("Index mapping "+protein.id());
                            w.write(String.format(Locale.ROOT,"%s,%s,%s,%s,%.1f,%.1f,%d,%d%n",state,panel,protein.id(),map.status(),map.identity(),map.coverage(),protein.length(),d.length));count++;
                        }
                        w.flush();
                        System.out.println(state+" "+panel+": "+proteins.size()+" exact mappings");
                    }
                }
            }
        }
        System.out.println("Verified "+count+" models in "+panels+" state-panel combinations using Transept-core.");
    }
}
