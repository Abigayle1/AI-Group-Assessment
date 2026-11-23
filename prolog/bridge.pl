% One JSON request per process. Persistent actions load and save road_data.pl.
:- use_module(library(http/json)).
:- use_module(conditions).
:- use_module(route_finding).
:- ensure_loaded(road_network).
:- initialization(main, main).

main :-
    catch((json_read_dict(user_input, Request), dispatch(Request, Response)),
          Error, (message_to_string(Error, Message), Response = _{ok:false, error:Message})),
    json_write_dict(current_output, Response), nl.

dispatch(Request, Response) :-
    dispatch_action(Request.action, Request, Response).

dispatch_action("condition_time", Request, _{ok:true, time:Time}) :-
    maplist(atom_string, Conditions, Request.conditions),
    effective_time(Request.base_time, Conditions, Time).

% This action remains useful for small, independent integration tests.
dispatch_action("traversals", Request, _{ok:true, edges:Edges}) :-
    maplist(assert_road, Request.roads),
    maplist(atom_string, Options, Request.options),
    findall(_{source:S, destination:D, road_id:Id, distance:Dist, time:T},
            eligible_traversal(S, D, Options, Id, Dist, T), Edges).

dispatch_action("list_roads", _, _{ok:true, roads:Roads}) :-
    load_network,
    all_roads(Roads).

dispatch_action("find_route", Request, Response) :-
    load_network,
    atom_string(Source, Request.source),
    atom_string(Destination, Request.destination),
    atom_string(Criterion, Request.criterion),
    maplist(atom_string, Options, Request.options),
    ( find_route(Source, Destination, Criterion, Options,
                 Path, totals(Distance, Time))
    -> Response = _{ok:true, found:true, path:Path, distance:Distance, time:Time}
    ; Response = _{ok:true, found:false} ).

dispatch_action("add_road", Request, _{ok:true}) :-
    load_network,
    request_road(Request.road, road(Id,S,D,Dist,T,Type,Conditions,Status,Direction)),
    add_road(Id,S,D,Dist,T,Type,Conditions,Status,Direction),
    save_network.

dispatch_action("update_road", Request, _{ok:true}) :-
    load_network,
    request_road(Request.road, road(Id,S,D,Dist,T,Type,Conditions,Status,Direction)),
    update_road(Id,S,D,Dist,T,Type,Conditions,Status,Direction),
    save_network.

dispatch_action("remove_road", Request, _{ok:true}) :-
    load_network,
    atom_string(Id, Request.id),
    remove_road(Id),
    save_network.

dispatch_action("replace_roads", Request, _{ok:true}) :-
    maplist(request_road, Request.roads, Roads),
    maplist(ensure_valid_road, Roads),
    findall(Id, member(road(Id,_,_,_,_,_,_,_,_), Roads), Ids),
    sort(Ids, UniqueIds),
    length(Ids, Count),
    length(UniqueIds, UniqueCount),
    ( Count =:= UniqueCount -> true ; domain_error(duplicate_road_ids, Ids) ),
    retractall(road(_,_,_,_,_,_,_,_,_)),
    maplist(assertz, Roads),
    save_network.

dispatch_action(Action, _, _) :-
    domain_error(action, Action).

request_road(R, road(Id,S,D,Dist,T,Type,Conditions,Status,Direction)) :-
    maplist(atom_string, [Id,S,D,Type,Status,Direction],
            [R.id,R.source,R.destination,R.type,R.status,R.direction]),
    maplist(atom_string, Conditions, R.conditions),
    Dist = R.distance,
    T = R.time.

assert_road(R) :-
    request_road(R, Road),
    ensure_valid_road(Road),
    assertz(Road).

all_roads(Roads) :-
    findall(_{id:Id, source:S, destination:D, distance:Dist, time:T,
              type:Type, conditions:Conditions, status:Status, direction:Direction},
            road(Id,S,D,Dist,T,Type,Conditions,Status,Direction), Roads).
