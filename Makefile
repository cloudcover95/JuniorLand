# SPDX-License-Identifier: MIT
# JuniorLand — Sovereign Terrestrial Kinematics, Spatial CAD/DFM & Host Envelope Gate

.PHONY: all test bench gate clean

all: gate

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

bench:
	PYTHONPATH=src python3 benchmarks/bench_juniorland.py

gate:
	PYTHONPATH=src python3 -m juniorland.cli --selftest
	PYTHONPATH=src python3 -m juniorland.mcp_stdio --selftest
	PYTHONPATH=src python3 -m unittest discover -s tests -v
	PYTHONPATH=src python3 benchmarks/bench_juniorland.py --selftest

clean:
	rm -rf build/ dist/ src/*.egg-info
