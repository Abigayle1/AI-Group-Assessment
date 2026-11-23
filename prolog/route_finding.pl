% Dijkstra searches the eligible road network for distance or travel time.
:- module(route_finding, [dijkstra/6, find_route/6, route_totals/3]).
:- use_module(conditions, [eligible_traversal/6]).

find_route(Source, Destination, Criterion, Options, Path, Totals) :-
    dijkstra(Source, Destination, Criterion, Options, Path, Totals).

% dijkstra(Source, Destination, Criterion, Options, Path, totals(Distance, Time)).
dijkstra(Source, Destination, Criterion, Options, Path, totals(Distance, Time)) :-
    memberchk(Criterion, [shortest, fastest]),
    is_list(Options),
    user:location(Source),
    user:location(Destination),
    search([0-state(Source, [Source], [], 0, 0)], [], Destination,
           Criterion, Options, ReversedPath, Steps),
    reverse(ReversedPath, Path),
    route_totals(Steps, Distance, Time).

% The first queue entry has the lowest distance or adjusted travel time.
search([_-state(Goal, Path, Steps, _, _)|_], _, Goal, _, _, Path, Steps) :- !.
search([_-state(Node, _, _, _, _)|Queue], Visited, Goal,
       Criterion, Options, Path, Steps) :-
    memberchk(Node, Visited), !,
    search(Queue, Visited, Goal, Criterion, Options, Path, Steps).
search([_-state(Node, PathSoFar, StepsSoFar, Distance, Time)|Queue],
       Visited, Goal, Criterion, Options, Path, Steps) :-
    findall(Cost-state(Next, [Next|PathSoFar], [step(RoadDistance, RoadTime)|StepsSoFar],
                       NewDistance, NewTime),
            ( eligible_traversal(Node, Next, Options, _, RoadDistance, RoadTime),
              \+ memberchk(Next, Visited),
              NewDistance is Distance + RoadDistance,
              NewTime is Time + RoadTime,
              route_cost(Criterion, NewDistance, NewTime, Cost) ),
            NewEntries),
    append(Queue, NewEntries, Unsorted),
    keysort(Unsorted, Sorted),
    search(Sorted, [Node|Visited], Goal, Criterion, Options, Path, Steps).

route_cost(shortest, Distance, _, Distance).
route_cost(fastest, _, Time, Time).

route_totals([], 0, 0).
route_totals([step(Distance, Time)|Rest], TotalDistance, TotalTime) :-
    route_totals(Rest, OtherDistance, OtherTime),
    TotalDistance is Distance + OtherDistance,
    TotalTime is Time + OtherTime.
