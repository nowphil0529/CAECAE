"""Continue iterating the housing case open in Fluent and print the monitored values per chunk.

Usage: python fl_continue_housing.py <total_iterations> [chunk]
Used to check that the stopping criterion in run_housing.py did not stop too early.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Experiment_02_Kim2013" / "scripts"))
from fl_session import connect  # noqa: E402

total = int(sys.argv[1])
chunk = int(sys.argv[2]) if len(sys.argv) > 2 else 200
solver = connect()          # keep the session object alive (s alone would drop the gRPC channel)
s = solver.settings


def rep(name):
    out = s.solution.report_definitions.compute(report_defs=[name])
    return float(list(out[0].values())[0][0])


def line(tag):
    print(f"{tag}: T_max {rep('t_max') - 273.15:.4f} C, T_end_avg {rep('t_end_avg') - 273.15:.4f} C, "
          f"q_in {rep('q_in'):.5f} W, q_far {rep('q_far'):.5f} W", flush=True)


line("start")
for done in range(chunk, total + 1, chunk):
    s.solution.run_calculation.iterate(iter_count=chunk)
    line(f"+{done} it")
