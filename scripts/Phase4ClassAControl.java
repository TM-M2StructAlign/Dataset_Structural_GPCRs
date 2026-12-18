import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.transept.io.FastaAlignmentReader;
import org.transept.io.ThreeLineTopologyReader;
import org.transept.objective.StructuralLddt;
import org.transept.run.BaselineScorer;
import org.transept.structure.MappingPolicy;
import org.transept.structure.MappingStatus;
import org.transept.structure.StructureLoader;

/** Creates sequence-only controls and verifies the paired Class A inputs with Transept-core. */
public final class Phase4ClassAControl {
  private static final List<String> STATES = List.of("active", "inactive");

  private Phase4ClassAControl() {}

  public static void main(String[] args) throws IOException {
    if (args.length == 2 && args[0].equals("--verify-installed")) {
      verifyInstalled(Path.of(args[1]).toAbsolutePath().normalize());
      return;
    }
    if (args.length != 1) {
      throw new IllegalArgumentException(
          "Usage: Phase4ClassAControl <audit-directory> or --verify-installed <dataset-root>");
    }
    Path root = Path.of(args[0]).toAbsolutePath().normalize();
    var alignmentRows = new StringBuilder("panel,cohort,receptors,center,method,relative_file\n");
    var mappingRows = new StringBuilder("panel,state,receptor,mapping_status,identity,coverage\n");
    var scoreRows = new StringBuilder("panel,state,method,SOPwTP,lDDT,relative_file\n");
    try (var inputs = Files.list(root.resolve("sequence_inputs"))) {
      for (Path fasta : inputs.filter(p -> p.toString().endsWith(".fasta")).sorted().toList()) {
        String panel = fasta.getFileName().toString().replaceFirst("\\.fasta$", "");
        var full = readInput(fasta);
        var paired = readInput(root.resolve("active/sequences/fasta").resolve(panel + ".fasta"));
        if (!paired.equals(readInput(root.resolve("inactive/sequences/fasta").resolve(panel + ".fasta")))) {
          throw new IOException("State sequence inputs differ: " + panel);
        }
        String fullControl = buildControl(root, panel, "full", full, alignmentRows);
        String pairedControl = paired.equals(full) ? fullControl
            : buildControl(root, panel, "paired", paired, alignmentRows);
        for (String state : STATES) {
          Path data = root.resolve(state);
          Path aligned = data.resolve("precomputed").resolve(panel)
              .resolve("control_center_star_" + panel + ".fasta");
          write(aligned, pairedControl);
          Path topology = data.resolve("sequences/tmregions").resolve(panel + "_predicted_topologies.3line");
          if (Files.exists(topology)) {
            score(root, data, state, panel, topology, aligned, mappingRows, scoreRows);
          }
        }
      }
    }
    write(root.resolve("alignment_provenance.csv"), alignmentRows.toString());
    write(root.resolve("core_mapping.csv"), mappingRows.toString());
    write(root.resolve("core_baselines.csv"), scoreRows.toString());
  }

  private static void verifyInstalled(Path root) throws IOException {
    Path active = root.resolve("conditions/active");
    Path inactive = root.resolve("conditions/inactive");
    var mappingRows = new StringBuilder("panel,profile,receptor,mapping_status,identity,coverage\n");
    var scoreRows = new StringBuilder("panel,profile,method,SOPwTP,lDDT,relative_file\n");
    var profiles = List.of("primary", "active", "inactive");
    var roots = List.of(root, active, inactive);
    int panels = 0;
    try (var inputs = Files.list(active.resolve("sequences/fasta"))) {
      for (Path fasta : inputs.filter(p -> p.toString().endsWith(".fasta")).sorted().toList()) {
        String panel = fasta.getFileName().toString().replaceFirst("\\.fasta$", "");
        Path tm = Path.of("sequences/tmregions", panel + "_predicted_topologies.3line");
        if (Files.mismatch(active.resolve(tm), inactive.resolve(tm)) != -1) {
          throw new IOException("Paired topologies differ for " + panel);
        }
        for (int i = 0; i < roots.size(); i++) {
          Path data = roots.get(i);
          Path aligned = data.resolve("precomputed").resolve(panel)
              .resolve("control_center_star_" + panel + ".fasta");
          score(root, data, profiles.get(i), panel, data.resolve(tm), aligned, mappingRows, scoreRows);
        }
        panels++;
      }
    }
    Path output = root.resolve("audit/phase4/installed_class_a");
    write(output.resolve("core_mapping.csv"), mappingRows.toString());
    write(output.resolve("core_baselines.csv"), scoreRows.toString());
    System.out.printf("Transept-core verified %d panel/profile combinations.%n", panels * roots.size());
  }

  private static void score(Path root, Path data, String state, String panel, Path topology,
      Path aligned, StringBuilder mappingRows, StringBuilder scoreRows) throws IOException {
    var proteins = new ThreeLineTopologyReader().read(topology);
    var structures = new StructureLoader(MappingPolicy.VERIFIED)
        .load(proteins, data.resolve("distances").resolve(panel),
            Optional.of(data.resolve("alphafold_pdb").resolve(panel)));
    var msa = new FastaAlignmentReader().read(aligned, proteins);
    if (structures.usableCount() != proteins.size()
        || !structures.hasComparableContact(msa, StructuralLddt.DEFAULT_CUTOFF)) {
      throw new IOException("Incomplete mapping or no comparable structural contacts: " + panel + " " + state);
    }
    for (var row : structures.mappings()) {
      if (row.status() != MappingStatus.NUMBERED || row.identity() != 1 || row.coverage() != 1) {
        throw new IOException("Inexact mapping: " + row.proteinId() + " " + panel + " " + state);
      }
      row(mappingRows, panel, state, row.proteinId(), row.status(), row.identity(), row.coverage());
    }
    var scorer = new BaselineScorer(data, MappingPolicy.VERIFIED, StructuralLddt.DEFAULT_CUTOFF);
    var results = scorer.score(panel, List.of(aligned));
    if (results.size() != 1) {
      throw new IOException("Expected a single baseline result: " + panel + " " + state);
    }
    var result = results.getFirst();
    if (!result.isScored() || result.values().stream().anyMatch(value -> !Double.isFinite(value))) {
      throw new IOException("Invalid baseline score: " + result.file() + " " + result.error());
    }
    row(scoreRows, panel, state, result.method(), result.values().get(0), result.values().get(1),
        root.relativize(aligned).toString().replace('\\', '/'));
  }

  private static String buildControl(Path root, String panel, String cohort,
      Map<String, String> sequences, StringBuilder rows) throws IOException {
    String center = sequences.keySet().iterator().next();
    String control = Phase4Pilot.controlAlignment(sequences, center);
    Path path = root.resolve("sequence_controls").resolve(cohort).resolve("control_center_star_" + panel + ".fasta");
    write(path, control);
    row(rows, panel, cohort, sequences.size(), center, "center_star_BLOSUM62_gap8",
        root.relativize(path).toString().replace('\\', '/'));
    return control;
  }

  private static Map<String, String> readInput(Path file) throws IOException {
    var lines = Files.readAllLines(file, StandardCharsets.US_ASCII);
    var sequences = new LinkedHashMap<String, String>();
    if (lines.size() < 4 || lines.size() % 2 != 0) {
      throw new IOException("Expected at least two unwrapped FASTA records: " + file);
    }
    for (int i = 0; i < lines.size(); i += 2) {
      String header = lines.get(i);
      String sequence = lines.get(i + 1);
      if (!header.matches(">[a-z0-9]+_human") || !sequence.matches("[ACDEFGHIKLMNPQRSTVWY]+")
          || sequences.putIfAbsent(header.substring(1), sequence) != null) {
        throw new IOException("Invalid FASTA record in " + file);
      }
    }
    return sequences;
  }

  private static void write(Path file, String text) throws IOException {
    Files.createDirectories(file.getParent());
    Files.writeString(file, text, StandardCharsets.US_ASCII);
  }

  private static void row(StringBuilder sb, Object... fields) {
    for (int i = 0; i < fields.length; i++) {
      if (i > 0) {
        sb.append(',');
      }
      sb.append(fields[i]);
    }
    sb.append('\n');
  }
}
