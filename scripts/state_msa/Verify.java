import java.nio.file.*;
import java.util.*;
import org.transept.run.*;
import org.transept.algorithm.*;
import org.transept.objective.*;
import org.transept.structure.*;
class Verify {
 public static void main(String[] args) throws Exception {
  System.out.println("dataset,method,SOPwTP,lDDT,file,status,message,sha256");
  for(String n:args){
   Path root=Path.of("work/Data");
   List<String> methods=new ArrayList<>();
   for(String a:"foldmason caretta mtmalign usalign mustang mafft clustalw muscle5 kalign tcoffee".split(" "))
    if(Files.exists(root.resolve("precomputed/"+n+"/"+a+"_"+n+".fasta")))methods.add(a);
   var cfg=new RunConfiguration(root,n,methods,Path.of("test-run",n),0L,AlgorithmConfiguration.withDefaults(20,10,1),AlgorithmType.NSGA_II,MappingPolicy.VERIFIED,15f,10,ObjectiveSet.SOPWTP_LDDT,false);
   var exp=Experiment.load(cfg);
   var p=exp.problem();
   for(var s:exp.seeds()){
    var sol=p.evaluate(p.createSolution(s.alignment()));
    double a=p.naturalValue(sol,0),b=p.naturalValue(sol,1);
    if(!Double.isFinite(a)||!Double.isFinite(b)) throw new Exception(n+s.method());
    System.out.println(n+","+s.method()+","+a+","+b+","+s.file()+",ok,,"+s.sha256());
   }
  }
 }
}
