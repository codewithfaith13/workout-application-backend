# Workout Application Backend

A RESTful API for a workout tracking app used by personal trainers. It manages workouts and reusable exercises, and records the reps, sets or duration of each exercise within a workout.

## Features

- Create, view and delete workouts and exercises
- Reuse the same exercise across many workouts
- Store reps, sets and duration for each exercise in a workout
- Validation at three levels: database constraints, model validations and Marshmallow schemas
- Database migrations, seed data and an automated test suite

## Tech Stack

Python, Flask, Flask-SQLAlchemy, Flask-Migrate, Marshmallow, SQLite, Pipenv, Pytest

## Project Structure

```
.
├── Pipfile
├── README.md
└── server
    ├── app.py        # Flask app and routes
    ├── models.py     # Models and Marshmallow schemas
    ├── seed.py       # Example data
    ├── migrations/
    └── tests/
```

## Getting Started

**Prerequisites:** Python 3 and Pipenv.

```bash
git clone https://github.com/codewithfaith13/workout-application-backend.git
cd workout-application-backend
pipenv install
pipenv shell
cd server
flask db upgrade head
python seed.py
```

Run the app:

```bash
flask run
```

The API is available at `http://127.0.0.1:5000`.

Run the tests:

```bash
pytest
```

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/workouts` | List all workouts |
| GET | `/workouts/<id>` | Get a workout with its exercises, reps, sets and duration |
| POST | `/workouts` | Create a workout |
| DELETE | `/workouts/<id>` | Delete a workout and its workout exercises |
| GET | `/exercises` | List all exercises |
| GET | `/exercises/<id>` | Get an exercise with the workouts it appears in |
| POST | `/exercises` | Create an exercise |
| DELETE | `/exercises/<id>` | Delete an exercise and its workout exercises |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout |

### Request bodies

- **Workout:** `date` (YYYY-MM-DD), `duration_minutes`, `notes` (optional)
- **Exercise:** `name`, `category`, `equipment_needed` (optional)
- **Workout exercise:** at least one of `reps`, `sets`, `duration_seconds`

### Example

```bash
curl -X POST http://127.0.0.1:5000/workouts \
  -H "Content-Type: application/json" \
  -d '{"date": "2026-12-10", "duration_minutes": 40, "notes": "Arms"}'
```

```json
{
  "date": "2026-12-10",
  "duration_minutes": 40,
  "id": 4,
  "notes": "Arms",
  "workout_exercises": []
}
```

Errors return JSON: `404` when a record is not found and `400` when the data is invalid.

## Author

Faith ([@codewithfaith13](https://github.com/codewithfaith13))
