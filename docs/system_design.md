# System Design

## Purpose

The application finds a route through a Jamaican road network. It supports
shortest distance, fastest estimated time, and selected road restrictions.
An administrator can add, update, and remove roads through the interface.

## Components

1. Tkinter Gui collects user choices and shows the path, distance, and time.
   tkinter_gui.py launches it. road_gui.py is an alternate interface.
2. integration.py checks Python input and sends JSON to SWI-Prolog.
3. prolog/bridge.pl loads the saved network for route and administrator calls.
4. prolog/road_network.pl manages road/9 facts and road_data.pl.
5. prolog/conditions.pl decides whether a road can be used and adjusts time.
6. prolog/route_finding.pl uses Dijkstra's algorithm for both route choices.

Each Python call starts a Prolog process. The bridge loads road_data.pl
for route searches and administrator actions. Successful edits save the
updated facts to that same file, so the next process sees the changes.

## Road fact

~~~prolog
road(Id, Source, Destination, Distance, Time, Type, Conditions, Status, Direction).
~~~

Distance is in kilometres. Stored time is the base time in minutes. Type is
paved or unpaved; status is open or closed; direction is one_way or two_way.
A condition list can contain broken_cistern, deep_pothole, potholes,
falling_rocks, or severely_damaged.

A one-way road runs from Source to Destination. A two-way road can be used in
both directions. Closed roads are never used. Each condition on a road adds
five minutes to its base travel time. For example, two conditions add ten
minutes. This also applies to roads damaged in the initial data.

## Route search

find_route/6 takes Source, Destination, Criterion, Options, Path, and Totals.
The criterion is shortest or fastest. Dijkstra uses eligible roads and
chooses the lowest total distance or adjusted time. The returned totals use
the same selected roads. If there is no valid path, the bridge returns
found: false.

Options can avoid unpaved roads, broken cisterns, and deep potholes. The
assignment mentions A*, BFS, and DFS for heuristic or loose-constraint cases.
The current interface has no such route option, so the required user choices
use Dijkstra.

## Validation and tests

Python checks entries before sending them. Prolog also validates new and
updated facts, including positive distance and time, distinct endpoints,
accepted categories, and unique IDs for new roads. Tests cover the Python
bridge and Prolog route and persistence behavior with a temporary database.
