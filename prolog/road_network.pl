% Member 1: Road Network and Data Management

:- dynamic road/9.

% Road format:
% road(ID, Source, Destination, Distance, Time,
%      Type, Conditions, Status, Direction).

% Initial Jamaican road network

road(r001, kingston, bull_bay, 12, 20, paved, [], open, two_way).
road(r002, bull_bay, yallahs, 18, 30, unpaved, [potholes], open, two_way).
road(r003, yallahs, morant_bay, 14, 22, paved, [], open, two_way).
road(r004, kingston, spanish_town, 25, 35, paved, [], open, two_way).
road(r005, spanish_town, old_harbour, 18, 25, unpaved, [broken_cisterns], open, two_way).
road(r006, old_harbour, may_pen, 22, 30, paved, [], open, two_way).
road(r007, may_pen, mandeville, 38, 50, unpaved, [deep_potholes], open, two_way).
road(r008, morant_bay, port_antonio, 42, 60, unpaved, [falling_rocks], open, two_way).
road(r009, port_antonio, buff_bay, 16, 25, paved, [], open, two_way).
road(r010, mandeville, santa_cruz, 32, 45, paved, [], open, two_way).
road(r011, santa_cruz, black_river, 20, 30, unpaved, [], open, one_way).

% Check whether a location exists in the road network.

location(Location) :-
    road(_, Location, _, _, _, _, _, _, _).

location(Location) :-
    road(_, _, Location, _, _, _, _, _, _).


% Find a valid connection between two locations.
% Closed roads cannot be traversed.

% Two-way road: allow travel in both directions.

traversal(Source, Destination, Distance, Time, Type) :-
    road(_, Source, Destination, Distance, Time,
         Type, _, open, two_way).

traversal(Source, Destination, Distance, Time, Type) :-
    road(_, Destination, Source, Distance, Time,
         Type, _, open, two_way).

% One-way road: allow travel only in its defined direction.

traversal(Source, Destination, Distance, Time, Type) :-
    road(_, Source, Destination, Distance, Time,
         Type, _, open, one_way).



% Add a new road to the network.

add_road(Id, Source, Destination, Distance, Time,
         Type, Conditions, Status, Direction) :-

    % Check that the road ID is unique.
    \+ road(Id, _, _, _, _, _, _, _, _),

    % Validate the road information.
    Source \= Destination,
    number(Distance),
    Distance > 0,
    number(Time),
    Time > 0,
    atom(Type),
    is_list(Conditions),
    member(Status, [open, closed]),
    member(Direction, [one_way, two_way]),

    % Add the road to the database.
    assertz(road(Id, Source, Destination, Distance, Time,
                 Type, Conditions, Status, Direction)).

% Update an existing road in the network.

update_road(Id, Source, Destination, Distance, Time,
            Type, Conditions, Status, Direction) :-

    % Check that the road ID already exists.
    road(Id, _, _, _, _, _, _, _, _),

    % Validate the updated information.
    Source \= Destination,
    number(Distance),
    Distance > 0,
    number(Time),
    Time > 0,
    atom(Type),
    is_list(Conditions),
    member(Status, [open, closed]),
    member(Direction, [one_way, two_way]),

    % Remove the old road information.
    retract(road(Id, _, _, _, _, _, _, _, _)),

    % Store the updated road information.
    assertz(road(Id, Source, Destination, Distance, Time,
                 Type, Conditions, Status, Direction)).

% Remove a road from the network using its ID.

remove_road(Id) :-
    retract(road(Id, _, _, _, _, _, _, _, _)).

% Save the current road network to a file.

save_network :-
    tell('road_data.pl'),
    listing(road/9),
    told.

% Load the saved road network from the file.

load_network :-
    retractall(road(_, _, _, _, _, _, _, _, _)),
    consult('road_data.pl').