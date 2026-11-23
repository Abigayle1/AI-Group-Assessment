# Rural Road Pathfinder

This school project uses a Python Tkinter interface and SWI-Prolog road network.
Prolog finds the shortest distance or fastest travel time with Dijkstra's
algorithm. Administrator changes to roads are saved in prolog/road_data.pl.

## Run

Install Python 3 with Tkinter and SWI-Prolog. Open a new terminal after
installation. From this folder, run:

~~~powershell
py -3 tkinter_gui.py
~~~

On systems where python3 is available, python3 tkinter_gui.py also works.
If swipl is not on PATH, set SWIPL to the full path of swipl.exe.
No Python packages need to be installed, so a virtual environment is optional.
SWI-Prolog is a separate program and is not installed inside a Python venv.

## Test

~~~powershell
py -3 -m unittest discover -s tests -v
~~~

The application tests use a temporary copy of the Prolog database, so they do
not change the project's sample roads.

## Files

- Tkinter Gui: the original dashboard layout, connected to Prolog.
- tkinter_gui.py: starts that dashboard and is the main interface.
- road_gui.py: the alternate interface, retained for comparison.
- integration.py: input checks and JSON calls to Prolog.
- prolog/bridge.pl: receives one JSON request and returns one JSON result.
- prolog/road_network.pl: road facts, validation, edits, and save/load.
- prolog/road_data.pl: saved road facts and initial sample network.
- prolog/conditions.pl: road restrictions and five minutes per road issue.
- prolog/route_finding.pl: Dijkstra route search and route totals.

See [System Design](docs/system_design.md), [User Manual](docs/user_manual.md),
and [Group Report Template](docs/group_report_template.md).
