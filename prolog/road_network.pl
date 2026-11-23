% Shared road/9 database. Times in stored facts are base minutes.
:- use_module(library(error)).
:- use_module(conditions, [effective_time/3]).
:- dynamic road/9.

network_file(Path) :-
    source_file(load_network, SourceFile),
    file_directory_name(SourceFile, Dir),
    directory_file_path(Dir, 'road_data.pl', Path).

valid_condition(Condition) :-
    memberchk(Condition, [broken_cistern, deep_pothole, potholes,
                          falling_rocks, severely_damaged]).

valid_road(road(Id, Source, Destination, Distance, Time, Type,
                Conditions, Status, Direction)) :-
    ground(road(Id, Source, Destination, Distance, Time, Type,
                Conditions, Status, Direction)),
    atom(Id), Id \== '',
    atom(Source), Source \== '',
    atom(Destination), Destination \== '',
    Source \== Destination,
    number(Distance), Distance > 0,
    number(Time), Time > 0,
    memberchk(Type, [paved, unpaved]),
    is_list(Conditions), maplist(valid_condition, Conditions),
    memberchk(Status, [open, closed]),
    memberchk(Direction, [one_way, two_way]).

ensure_valid_road(Road) :-
    ( valid_road(Road) -> true ; domain_error(road, Road) ).

location(Location) :- road(_, Location, _, _, _, _, _, _, _).
location(Location) :- road(_, _, Location, _, _, _, _, _, _).

% The baseline traversal/5 returns adjusted time and respects direction/status.
traversal(Source, Destination, Distance, Time, Type) :-
    road(_, A, B, Distance, BaseTime, Type, Conditions, open, Direction),
    ( Source = A, Destination = B
    ; Direction == two_way, A \== B, Source = B, Destination = A ),
    effective_time(BaseTime, Conditions, Time).

add_road(Id, Source, Destination, Distance, Time, Type,
         Conditions, Status, Direction) :-
    Road = road(Id, Source, Destination, Distance, Time, Type,
                Conditions, Status, Direction),
    ensure_valid_road(Road),
    ( road(Id, _, _, _, _, _, _, _, _) -> domain_error(duplicate_road_id, Id) ; true ),
    assertz(Road).

update_road(Id, Source, Destination, Distance, Time, Type,
            Conditions, Status, Direction) :-
    Road = road(Id, Source, Destination, Distance, Time, Type,
                Conditions, Status, Direction),
    ensure_valid_road(Road),
    ( road(Id, _, _, _, _, _, _, _, _) -> true ; existence_error(road, Id) ),
    retractall(road(Id, _, _, _, _, _, _, _, _)),
    assertz(Road).

remove_road(Id) :-
    ( retract(road(Id, _, _, _, _, _, _, _, _)) -> true
    ; existence_error(road, Id) ).

load_network :-
    network_file(Path),
    retractall(road(_, _, _, _, _, _, _, _, _)),
    consult(Path).

save_network :-
    network_file(Path),
    tell(Path),
    listing(road/9),
    told.
