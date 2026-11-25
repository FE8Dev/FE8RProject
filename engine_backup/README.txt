Backup of FE8R custom engine code as it was on the old engine, taken 2026-11-24.
Base: rainlash/lt-maker commit e2a7d7f57e3c8aaf22d57c4f943e66dd38a3d5d3
Source: Desktop/lt-maker 08-04-25

fe8r_modified_files.patch - git diff of the 30 modified files (apply with: git apply)
files/ - full copies of the 30 modified files plus the 5 new engine files and 2 pixmaps, same paths as in lt-maker
See ../ENGINE_CHANGES.md for the description.

fe8r_port_on_latest_8c7eb96.patch - the same features ported to the current engine (upstream 8c7eb966f); app.zip in the repo root is built from it
test_scripts/, level_sweep/, pair_force/, evolution_prototype/, formshift_prototype/ - headless checks, run from the engine folder with PROJECT set to the .ltproj path
palette_work/ - palettes.json and the script that writes its palettes into the project
