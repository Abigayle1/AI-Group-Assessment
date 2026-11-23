# Rural Road Pathfinder

This school project uses a Python Tkinter interface and SWI-Prolog road network.
Prolog finds the shortest distance or fastest travel time with Dijkstra's
algorithm. Administrator changes to roads are saved in prolog/road_data.pl.

## Run

Install Python 3 with Tkinter and SWI-Prolog. Then, from this folder:

~~~powershell
python road_gui.py
~~~

If swipl is not on PATH, set SWIPL to the full path of swipl.exe.
No Python packages need to be installed.

## Test

~~~powershell
python -m unittest discover -s tests -v
~~~

The application tests use a temporary copy of the Prolog database, so they do
not change the project's sample roads.

## Files

- road_gui.py: route and administrator screens.
- integration.py: input checks and JSON calls to Prolog.
- prolog/bridge.pl: receives one JSON request and returns one JSON result.
- prolog/road_network.pl: road facts, validation, edits, and save/load.
- prolog/road_data.pl: saved road facts and initial sample network.
- prolog/conditions.pl: road restrictions and five-minute damage adjustment.
- prolog/route_finding.pl: Dijkstra route search and route totals.

See [System Design](docs/system_design.md), [User Manual](docs/user_manual.md),
and [Group Report Template](docs/group_report_template.md).
