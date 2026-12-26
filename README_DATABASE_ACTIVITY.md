# AirScope Pro — Real SQLite Database + Activity Log

## What this version adds
- SQLite file: `airscope.db` in the same folder as `app.py`.
- Database activity log table: `activity_log`.
- Website activity panel showing successful CSV imports, added records, edited records, and deleted records.
- `GET /api/activity` endpoint used by the activity panel.
- Add/edit/delete operations continue to save through the Flask backend to SQLite.

## Run on macOS
1. Extract the project folder.
2. Open Terminal and `cd` into the extracted folder.
3. Create/activate a virtual environment if desired:
   `python3 -m venv .venv && source .venv/bin/activate`
4. Install packages: `pip install -r requirements.txt`
5. Put your dataset CSV beside `app.py` (or upload it from the website).
6. Run: `python app.py`
7. Open `http://127.0.0.1:5000`.
8. Use Add record, Edit, Delete, or CSV upload. The Database activity log at the bottom updates after successful actions.

## View the physical database
Install DB Browser for SQLite from https://sqlitebrowser.org/.
Open the `airscope.db` file next to `app.py`, then choose Browse Data and select `air_records` or `activity_log`. If DB Browser was already open while the website changed data, click its refresh/reopen controls to reload the database view.

## Important
- Keep `app.py`, `database.py`, `requirements.txt`, and the `static` folder together.
- Do not open a different `airscope.db` copy. The app writes to the database beside `database.py`.
- Back up an existing `airscope.db` before replacing project files.
- Activity records are stored in SQLite, so they remain after the server restarts.
