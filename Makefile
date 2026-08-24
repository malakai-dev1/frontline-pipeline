.PHONY: setup test demo export serve

setup:
	uv sync --extra dev

test:
	uv run pytest -q

# Offline end-to-end: sample events -> grid -> front -> scenario file
demo: export
	uv run frontline grid

export:
	uv run frontline export --out scenario_frontline.yaml

serve:
	uv run frontline serve
