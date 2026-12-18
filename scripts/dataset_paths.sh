#!/usr/bin/env bash
# Shared paths for benchmark workflows launched from any working directory.
benchmark_checkout="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
if [[ -z "${BENCHMARK_DATA_ROOT:-}" ]]; then
    BENCHMARK_DATA_ROOT="$benchmark_checkout/Data"
    if [[ ! -d "$BENCHMARK_DATA_ROOT" && -d "$benchmark_checkout/GPCRdb" ]]; then
        BENCHMARK_DATA_ROOT="$benchmark_checkout/GPCRdb"
    fi
fi
if [[ -d "$BENCHMARK_DATA_ROOT" ]]; then
    BENCHMARK_DATA_ROOT="$(cd -- "$BENCHMARK_DATA_ROOT" && pwd -P)"
fi
BENCHMARK_REFERENCE_ROOT="$BENCHMARK_DATA_ROOT/GPCRdb_reference_alignments"
if [[ ! -d "$BENCHMARK_REFERENCE_ROOT" && -d "$BENCHMARK_DATA_ROOT/reference_alignments" ]]; then
    BENCHMARK_REFERENCE_ROOT="$BENCHMARK_DATA_ROOT/reference_alignments"
fi
