"""Continue iterating the case open in Fluent and print the heat rate after each chunk.

Usage: python fl_continue.py <total_iterations> [chunk]
Used to check that the stopping criterion in run_case.py did not stop too early.
"""
import sys

from fl_session import connect

total = int(sys.argv[1])
chunk = int(sys.argv[2]) if len(sys.argv) > 2 else 200
solver = connect()          # keep the session object alive (s alone would drop the gRPC channel)
s = solver.settings


def q(name):
    out = s.solution.report_definitions.compute(report_defs=[name])
    return float(list(out[0].values())[0][0])


print(f"start: q_base = {q('q_base'):.6f}, q_far = {q('q_far'):.6f}")
for done in range(chunk, total + 1, chunk):
    s.solution.run_calculation.iterate(iter_count=chunk)
    print(f"+{done} it: q_base = {q('q_base'):.6f}, q_far = {q('q_far'):.6f}")
