# How to Run the Program

This guide covers setting up, adding your own timetable, running each part and understanding the results.

Type every command in a terminal opened in the project folder, `timetable-clash-detector`. In VS Code, open the folder and choose **Terminal > New Terminal**.

## 1. Set up (once)

| Needed | Used for | Check it with |
|---|---|---|
| Python 3.11 or newer | Main program and API | `python --version` |
| SWI-Prolog, added to PATH | Prolog version | `swipl --version` |

Then install the packages for the API and the tests:

```
python -m pip install -r requirements.txt
```

## 2. Quick start

```
python src/main.py samples/few
```

This checks the sample timetable in `samples/few`, prints a report and saves the results in `output/`.

## 3. Add your own timetable

The program reads a folder that contains three CSV files. You put the files in a folder and give the program its name. You can also upload them in a browser: see section 5.

1. Make a folder in the project, such as `my_exams`.
2. Put these three files in it, with exactly these names and column headings:

**`rooms.csv`**: each room and how many students it holds

```
room,capacity
LT-1,100
Great Hall,500
```

**`timetable.csv`**: each paper, with its date, session and room

```
course,date,session,room
CSM251,2026-05-12,AM,LT-1
MATH221,2026-05-12,AM,Great Hall
```

**`registrations.csv`**: one row for each course a student takes

```
student,course
10432,CSM251
10432,MATH221
```

3. Run the program on your folder:

```
python src/main.py my_exams
```

### Rules for the files

| Item | Rule |
|---|---|
| Date | `YYYY-MM-DD`, such as `2026-05-12` |
| Session | `AM` or `PM` |
| Room | Must be listed in `rooms.csv`, spelled the same way |
| Course | Must be listed in `timetable.csv`. `csm 251` and `CSM251` count as the same course |
| Capacity | A whole number above 0 |

**Using Excel:** save each file as **CSV UTF-8 (Comma delimited)**. Excel may change dates to a form like `12/05/2026`, which the program reports as invalid. To prevent this, format the date column as Text before typing the dates.

Rows with mistakes are skipped and listed at the top of the report with their line numbers. Correct them and run the program again.

## 4. Read the results

The report appears on the screen, and three files are saved in `output/`. Each run replaces the files from the last one.

| File | Contents |
|---|---|
| `report.txt` | The report shown on the screen |
| `problems.csv` | One row for each problem; opens in Excel |
| `corrected_timetable.csv` | The timetable after the suggested moves |

| Line in the report | Meaning |
|---|---|
| `CLASH: 10432 CSM251 MATH221 (2026-05-12 AM)` | The student has both papers in the same session |
| `OVER CAPACITY: LT-2 180/150` | 180 students are in a room that holds 150 |
| `DOUBLE BOOKED: LT-1 MATH223 STAT201 (2026-05-13 AM)` | Two papers are in one room at the same time |
| `HEAVY DAY: 30001 CSM251 CSM357 CSM395 (2026-05-12)` | The student has more than two papers that day |
| `CONSECUTIVE: 10434 ENG101 STAT201 (2026-05-13)` | The student has a morning and an afternoon paper that day |
| `Move CSM281 to Great Hall (2026-05-12 AM)` | A suggested change |
| `No valid slot for CSM251` | The program could not fix this course |

To check the corrected timetable, copy `output/corrected_timetable.csv` into your folder, rename it `timetable.csv` and run the program again. Keep a copy of the original first.

## 5. Run the web API

The API lets other programs use the clash detector.

```
python src/api.py samples/few
```

Leave this terminal open, because the server stops when it closes. Press `Ctrl+C` to stop it.

Open http://127.0.0.1:8000 in a browser to see the Swagger page. To try an address, click it, then **Try it out**, then **Execute**.

There are three ways to use it:

| Way | How |
|---|---|
| Read results for a folder | Start the server with your folder, then open an address such as http://127.0.0.1:8000/clashes. Restart the server after changing the files |
| Upload your files | On the Swagger page, open `POST /upload`, click **Try it out**, choose your three CSV files and click **Execute** |
| Send a timetable from another program | Send it as JSON to `POST /check`. No folder or restart is needed for the data you send |

To send the sample request, open a second terminal and run this in PowerShell:

```
curl.exe -X POST http://127.0.0.1:8000/check -H "Content-Type: application/json" --data "@samples/api/request.json"
```

All addresses, fields and errors are described in `API.md`.

## 6. Run the Prolog version

```
swipl src/timetable.pl samples/few
```

It prints the clashes, rooms over capacity and heavy days, which should match the Python report. It expects files without mistakes, so run the Python version first.

To ask your own questions, start Prolog with `swipl -l src/timetable.pl`, then type:

```
load_data('samples/few').
clash('10432', A, B).
halt.
```

## 7. Run the tests

```
python -m pytest -v
python -m ruff check .
```

The first command runs every test. The second looks for mistakes in the code. Prolog tests are skipped if `swipl` is not on the PATH.

## 8. Sample folders

| Folder | Shows |
|---|---|
| `samples/clean` | A timetable with no problems |
| `samples/few` | Both scenarios from the brief |
| `samples/many` | A large number of every type of problem |
| `samples/invalid` | Files with mistakes in them |

## 9. How it works

```
rooms.csv, timetable.csv, registrations.csv        JSON from another program
                    \                               /
                     loader.py: read and check rows
                                  |
                     checks.py: find the problems
                                  |
                     suggest.py: find better slots
                       /                      \
      main.py and report.py                 api.py
      report and CSV files                  JSON answer
```

1. **Load.** `loader.py` reads the data and skips rows with mistakes, noting each one.
2. **Check.** `checks.py` finds clashes, room problems, heavy days and consecutive papers.
3. **Suggest.** `suggest.py` takes the course with the most conflicts first and moves it to the earliest slot with no clash and a free room that is big enough.
4. **Report.** `report.py` writes the report and CSV files, or `api.py` returns the results as JSON.

`timetable.pl` reads the same CSV files separately and finds the problems with rules instead of steps.

## 10. Common problems

| Message | What to do |
|---|---|
| `Usage: python src/main.py <dataset folder>` | The folder name is missing or wrong. Check that the terminal is in the project folder |
| `rooms.csv: file not found` | Check the file name and that the file is in your folder |
| `rooms.csv: missing column: capacity` | Correct the headings in the first row |
| `rooms.csv: not saved as UTF-8` | Save it again as CSV UTF-8 |
| `invalid date '12/05/2026'` | Write the date as `2026-05-12` |
| `No module named 'fastapi'` | Run `python -m pip install -r requirements.txt` |
| `swipl` is not recognised | Add SWI-Prolog to PATH, then open a new terminal |
| The server says the address or port is already in use | Another copy is running. Stop it with `Ctrl+C` in its terminal |
