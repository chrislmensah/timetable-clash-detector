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
           ( course_code(Code, Course), assertz(registered(Student, Course)) )).

% read_rows(+Folder, +Name, -Rows): read a CSV file without its header.
read_rows(Folder, Name, Rows) :-
    directory_file_path(Folder, Name, Path),
    csv_read_file(Path, [_Header|Data], [convert(false)]),
    sort(Data, Rows).       % sort also removes repeated rows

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

% main: check the dataset folder given on the command line.
main :-
    current_prolog_flag(argv, [Folder]),
    exists_directory(Folder),
    !,
    load_data(Folder),
    print_clashes.
main :-
    format(user_error, "Usage: swipl src/timetable.pl <dataset folder>~n", []),
    halt(1).
