.PHONY: generate monitor test dashboard all clean
generate:
	python3 src/generate_telemetry.py
monitor: generate
	python3 src/run_monitor.py
test: monitor
	python3 -m unittest discover -s tests -v
dashboard: monitor
	python3 src/build_dashboard.py
all: generate
	python3 src/run_monitor.py
	python3 -m unittest discover -s tests -v
	python3 src/build_dashboard.py
clean:
	rm -f data/raw/*.csv data/warehouse/*.db dashboard/data.js
