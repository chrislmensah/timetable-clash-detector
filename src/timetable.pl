% Prolog version of the checks.
% Run with: swipl src/timetable.pl <dataset folder>

:- use_module(library(csv)).
:- initialization(main, main).

% Facts loaded from the CSV files.
:- dynamic registered/2.    % registered(Student, Course)
:- dynamic room/2.          % room(Room, Capacity)
:- dynamic exam/4.          % exam(Course, Date, Session, Room)


% clash(?Student, ?A, ?B): Student takes A and B, which are in the same session.
clash(Student, A, B) :-
    registered(Student, A),
    registered(Student, B),
    A @< B,                 % report each pair once, in alphabetical order
    exam(A, Date, Session, _),
    exam(B, Date, Session, _).

% over_capacity(?Course, ?Room): Course has more students than its room holds.
over_capacity(Course, Room) :-
    exam(Course, _, _, Room),
    room(Room, Capacity),
    enrolled(Course, Count),
    Count > Capacity.

% heavy_day(?Student, ?Date): Student has more than two papers on Date.
heavy_day(Student, Date) :-
    papers_on_day(Student, Date, Courses),
    length(Courses, Count),
    Count > 2.

% enrolled(+Course, -Count): Count is the number of students taking Course.
enrolled(Course, Count) :-
    findall(Student, registered(Student, Course), Students),
    length(Students, Count).

% papers_on_day(?Student, ?Date, -Courses): the courses Student sits on Date.
papers_on_day(Student, Date, Courses) :-
    setof(Course,
          Session^Room^( registered(Student, Course),
                         exam(Course, Date, Session, Room) ),
          Courses).


% load_data(+Folder): turn the three CSV files into facts.
load_data(Folder) :-
    read_rows(Folder, 'rooms.csv', Rooms),
    forall(member(row(Room, Text), Rooms),
           ( atom_number(Text, Capacity), assertz(room(Room, Capacity)) )),
    read_rows(Folder, 'timetable.csv', Exams),
    forall(member(row(Code, Date, Session, Room), Exams),
           ( course_code(Code, Course), assertz(exam(Course, Date, Session, Room)) )),
    read_rows(Folder, 'registrations.csv', Registrations),
    forall(member(row(Student, Code), Registrations),
           ( course_code(Code, Course), add_registration(Student, Course) )).

% add_registration(+Student, +Course): store a registration once only.
add_registration(Student, Course) :- registered(Student, Course), !.
add_registration(Student, Course) :- assertz(registered(Student, Course)).

% read_rows(+Folder, +Name, -Rows): read a CSV file without its header.
read_rows(Folder, Name, Rows) :-
    directory_file_path(Folder, Name, Path),
    csv_read_file(Path, [_Header|Data], [convert(false)]),
    sort(Data, Rows).

% course_code(+Text, -Course): 'csm 251' becomes 'CSM251', as in loader.py.
course_code(Text, Course) :-
    upcase_atom(Text, Upper),
    atomic_list_concat(Parts, ' ', Upper),
    atomic_list_concat(Parts, Course).


% print_clashes: print the number of clashes, then one line for each.
print_clashes :-
    findall(clash(S, A, B), clash(S, A, B), Found),
    sort(Found, Clashes),
    length(Clashes, Count),
    format("Clashes: ~w~n", [Count]),
    forall(member(clash(S, A, B), Clashes),
           ( exam(A, Date, Session, _),
             format("CLASH: ~w ~w ~w (~w ~w)~n", [S, A, B, Date, Session]) )).

% print_over_capacity: print the number of papers too big for their room, then each one.
print_over_capacity :-
    findall(Course-Room, over_capacity(Course, Room), Found),
    sort(Found, Problems),
    length(Problems, Total),
    format("Rooms over capacity: ~w~n", [Total]),
    forall(member(Course-Room, Problems),
           ( enrolled(Course, Count), room(Room, Capacity),
             format("OVER CAPACITY: ~w ~w/~w~n", [Room, Count, Capacity]) )).

% print_heavy_days: print the number of heavy days, then one line for each.
print_heavy_days :-
    findall(Student-Date, heavy_day(Student, Date), Found),
    sort(Found, Days),
    length(Days, Total),
    format("Heavy days: ~w~n", [Total]),
    forall(member(Student-Date, Days),
           ( papers_on_day(Student, Date, Courses),
             atomic_list_concat(Courses, ' ', Text),
             format("HEAVY DAY: ~w ~w (~w)~n", [Student, Text, Date]) )).

% main: check the dataset folder given on the command line.
main :-
    current_prolog_flag(argv, [Folder]),
    exists_directory(Folder),
    !,
    load_data(Folder),
    print_clashes,
    print_over_capacity,
    print_heavy_days.
main :-
    format(user_error, "Usage: swipl src/timetable.pl <dataset folder>~n", []),
    halt(1).
