import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.transept.io.FastaAlignmentReader;
import org.transept.io.ThreeLineTopologyReader;
import org.transept.model.ProteinSequence;
import org.transept.model.ProteinSet;
import org.transept.objective.StructuralLddt;
import org.transept.objective.SubstitutionMatrix;
import org.transept.run.BaselineScorer;
import org.transept.structure.MappingPolicy;
import org.transept.structure.MappingStatus;
import org.transept.structure.StructureLoader;

/** Executes the published structural loader and baseline scorer for the paired pilot. */
public final class Phase4Pilot {
  private static final String DATASET = "glycoprotein_pilot";
  private static final String CENTER = "lshr_human";
  private static final int GAP = -8;

  private Phase4Pilot() {}

  private record Pair(String center, String other) {}

  private record Placement(char[] residues, StringBuilder[] insertions) {}

  public static void main(String[] args) throws IOException {
    if (args.length != 1) {
      throw new IllegalArgumentException("Usage: Phase4Pilot <phase4-directory>");
    }
    Path root = Path.of(args[0]).toAbsolutePath().normalize();
    List<String> states = List.of("active", "inactive");
    ProteinSet proteins = topology(root.resolve("active"));
    ProteinSet comparison = topology(root.resolve("inactive"));
    if (!proteins.proteins().equals(comparison.proteins())) {
      throw new IOException("The two state datasets have different sequence or topology input");
    }
    String alignment = controlAlignment(proteins);
    String controlName = "control_center_star_" + DATASET + ".fasta";
    StringBuilder mapping =
        new StringBuilder("state,receptor,status,identity,coverage,comparable_control_contact\n");
    StringBuilder baseline =
        new StringBuilder("state,method,SOPwTP,lDDT,relative_file,status,message\n");
    for (String state : states) {
      Path dataset = root.resolve(state);
      Path aligned = dataset.resolve("precomputed").resolve(DATASET).resolve(controlName);
      Files.writeString(aligned, alignment, StandardCharsets.US_ASCII);
      var structures = new StructureLoader(MappingPolicy.VERIFIED)
          .load(proteins, dataset.resolve("distances").resolve(DATASET),
              Optional.of(dataset.resolve("alphafold_pdb").resolve(DATASET)));
      var msa = new FastaAlignmentReader().read(aligned, proteins);
      boolean contact = structures.hasComparableContact(msa, StructuralLddt.DEFAULT_CUTOFF);
      if (structures.usableCount() != proteins.size() || !contact) {
        throw new IOException("Structural loading or comparable contact failed for " + state);
      }
      for (var row : structures.mappings()) {
        if (row.status() != MappingStatus.NUMBERED || row.identity() != 1 || row.coverage() != 1) {
          throw new IOException("Mapping is not exact for " + row.proteinId());
        }
        row(mapping, state, row.proteinId(), row.status().name(), row.identity(), row.coverage(), contact);
      }
      var scorer = new BaselineScorer(dataset, MappingPolicy.VERIFIED, StructuralLddt.DEFAULT_CUTOFF);
      for (var r : scorer.score(DATASET)) {
        var ok = r.isScored();
        if (!ok || r.values().stream().anyMatch(value -> !Double.isFinite(value))) {
          throw new IOException("Unscored or nonfinite pilot alignment: " + r.file() + " " + r.error());
        }
        row(baseline, state, r.method(), r.values().get(0), r.values().get(1),
            r.file().replace('\\', '/'), "ok", "");
      }
    }
    Files.writeString(root.resolve("core_mapping.csv"), mapping, StandardCharsets.UTF_8);
    Files.writeString(root.resolve("core_baselines.csv"), baseline, StandardCharsets.UTF_8);
    System.out.println("Validated two state datasets with exact mappings and finite baseline scores.");
  }

  private static ProteinSet topology(Path dataset) throws IOException {
    return new ThreeLineTopologyReader().read(
        dataset.resolve("sequences/tmregions/" + DATASET + "_predicted_topologies.3line"));
  }

  private static void row(StringBuilder sb, Object... fields) {
    for (int i = 0; i < fields.length; i++) {
      if (i > 0) {
        sb.append(',');
      }
      sb.append('"').append(fields[i].toString().replace("\"", "\"\"")).append('"');
    }
    sb.append('\n');
  }

  private static String controlAlignment(ProteinSet proteins) {
    Map<String, String> sequences = new LinkedHashMap<>();
    for (ProteinSequence protein : proteins.proteins()) {
      sequences.put(protein.id(), protein.residues());
    }
    return controlAlignment(sequences, CENTER);
  }

  static String controlAlignment(Map<String, String> sequences, String centerId) {
    String center = sequences.get(centerId);
    List<Placement> placements = new ArrayList<>();
    int[] insertionWidths = new int[center.length() + 1];
    for (var protein : sequences.entrySet()) {
      String sequence = protein.getValue();
      Pair pair = protein.getKey().equals(centerId) ? new Pair(center, center) : align(center, sequence);
      Placement placed = place(pair, center.length());
      placements.add(placed);
      for (int i = 0; i < insertionWidths.length; i++) {
        insertionWidths[i] = Math.max(insertionWidths[i], placed.insertions()[i].length());
      }
    }
    StringBuilder out = new StringBuilder();
    int index = 0;
    for (String id : sequences.keySet()) {
      out.append('>').append(id).append('\n');
      Placement placed = placements.get(index++);
      for (int p = 0; p < insertionWidths.length; p++) {
        StringBuilder block = placed.insertions()[p];
        out.append(block).append("-".repeat(insertionWidths[p] - block.length()));
        if (p < center.length()) {
          out.append(placed.residues()[p]);
        }
      }
      out.append('\n');
    }
    return out.toString();
  }

  private static Placement place(Pair pair, int length) {
    char[] aligned = new char[length];
    StringBuilder[] insertions = new StringBuilder[length + 1];
    for (int i = 0; i < insertions.length; i++) {
      insertions[i] = new StringBuilder();
    }
    int pos = 0;
    for (int col = 0; col < pair.center().length(); col++) {
      char other = pair.other().charAt(col);
      if (pair.center().charAt(col) == '-') {
        insertions[pos].append(other);
      } else {
        aligned[pos++] = other;
      }
    }
    if (pos != length) {
      throw new IllegalStateException("The center alignment lost residues");
    }
    return new Placement(aligned, insertions);
  }

  /** Global alignment with linear gaps; ties prefer diagonal, then up, then left. */
  private static Pair align(String first, String second) {
    int[][] scores = new int[first.length() + 1][second.length() + 1];
    byte[][] trace = new byte[scores.length][scores[0].length];
    for (int i = 1; i < scores.length; i++) {
      scores[i][0] = i * GAP;
      trace[i][0] = 1;
    }
    for (int j = 1; j < scores[0].length; j++) {
      scores[0][j] = j * GAP;
      trace[0][j] = 2;
    }
    for (int i = 1; i < scores.length; i++) {
      for (int j = 1; j < scores[0].length; j++) {
        int diagonal = scores[i - 1][j - 1]
            + SubstitutionMatrix.BLOSUM62.score(first.charAt(i - 1), second.charAt(j - 1));
        int up = scores[i - 1][j] + GAP;
        int left = scores[i][j - 1] + GAP;
        if (diagonal >= up && diagonal >= left) {
          scores[i][j] = diagonal;
        } else if (up >= left) {
          scores[i][j] = up;
          trace[i][j] = 1;
        } else {
          scores[i][j] = left;
          trace[i][j] = 2;
        }
      }
    }
    StringBuilder a = new StringBuilder();
    StringBuilder b = new StringBuilder();
    int i = first.length();
    int j = second.length();
    while (i > 0 || j > 0) {
      byte next = trace[i][j];
      a.append(next == 2 ? '-' : first.charAt(--i));
      b.append(next == 1 ? '-' : second.charAt(--j));
    }
    return new Pair(a.reverse().toString(), b.reverse().toString());
  }
}
