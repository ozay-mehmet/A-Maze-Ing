PYTHON = python3
MAIN = a_maze_ing.py
CONFIG = config.txt

install:
	$(PYTHON) -m pip install -r requirements.txt

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

package:
	$(PYTHON) -m pip wheel . -w . --no-deps
	tar -czf mazegen.tar.gz pyproject.toml LICENSE.md README.md mazegen
	cp mazegen.tar.gz mazegen-1.0.0.tar.gz

clean:
	$(PYTHON) -c "import shutil, pathlib; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('__pycache__')]; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('.mypy_cache')]; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('*.egg-info')]; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('build') if p.is_dir()]"

lint:
	flake8 .
	$(PYTHON) -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	$(PYTHON) -m mypy . --strict

.PHONY: install run debug package clean lint lint-strict
