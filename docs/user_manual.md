# User Manual

## Start the program

Install Python 3 and SWI-Prolog, open a terminal in the project folder, and
run python tkinter_gui.py. The program opens with sample Jamaican roads from
prolog/road_data.pl.

## Find a route

1. Enter a source and destination. Use names shown in the road table, such
   as kingston and old_harbour.
2. Choose shortest for kilometres or fastest for estimated minutes.
3. Select any avoidance choices. Closed roads are always excluded.
4. Click **Find Route**. The result shows the places, kilometres, and minutes.
   If no valid route exists, it says so.

For example, the initial network gives
kingston → spanish_town → old_harbour, **43 km** and **65 minutes**.
The broken_cistern on the second road adds five minutes to its base time.
Choosing fastest for the same journey takes the direct road: 50 km and
50 minutes. Choosing avoid_unpaved also takes the direct road.
The reverse trip from black_river to santa_cruz has no route because their
connecting road is one-way in the other direction.

## Manage roads

Open **Administrator: Road Management** to see all saved facts.
**Add New Road** creates a road. Select a row and use **Update Selected Road**
to edit its details, condition, or status. **Delete Selected Road** removes it.
Changes are saved to prolog/road_data.pl automatically and affect the next
route search.
**Save Database** exports a JSON backup; **Load Database** imports a JSON
backup into the Prolog road database.

Use a unique ID, two different place names, positive distance and time, and
the choices provided in the form. If a road is blocked, set its status to
closed. Set one_way when travel is allowed only from source to destination.
Each selected road issue adds five minutes to travel time. Selecting two
issues adds ten minutes. The **Condition Time Calculator** follows the same
rule. The Add New Road form opens blank; choose all details before saving.

## Travel time calculator

The **Condition Time Calculator** tab adds five minutes for each selected
issue. It does not edit a road. Use **Administrator: Road Management** to
save a condition change.
