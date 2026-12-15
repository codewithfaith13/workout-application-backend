# Workout Application Backend

A Flask API for a workout tracking app used by personal trainers. It tracks workouts and the exercises in them, including reps, sets or duration for each exercise. Exercises are reusable, so the same exercise can be added to many workouts.

Built with Flask, Flask-SQLAlchemy, Flask-Migrate and Marshmallow.

## Models

- **Exercise**: name, category, equipment_needed
- **Workout**: date, duration_minutes, notes
- **WorkoutExercise** (join table): workout_id, exercise_id, reps, sets, duration_seconds

A workout has many exercises through WorkoutExercise, and an exercise has many workouts through WorkoutExercise.

## Installation

```bash
git clone https://github.com/codewithfaith13/workout-application-backend.git
cd workout-application-backend
pipenv install
pipenv shell
cd server
flask db upgrade head
python seed.py
```

`flask db upgrade head` builds the database from the included migration. Running `python seed.py` again resets the data (no duplicates).

## Run

```bash
cd server
flask run
```

The API runs at http://127.0.0.1:5000. (Or run `python app.py` to use port 5555.)

## Tests

```bash
cd server
pytest
```

## Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/workouts` | List all workouts |
| GET | `/workouts/<id>` | Show one workout with its exercises, including reps, sets and duration |
| POST | `/workouts` | Create a workout. Body: `date` (YYYY-MM-DD), `duration_minutes`, `notes` (optional) |
| DELETE | `/workouts/<id>` | Delete a workout and its workout_exercises |
| GET | `/exercises` | List all exercises |
| GET | `/exercises/<id>` | Show one exercise with the workouts it is in |
| POST | `/exercises` | Create an exercise. Body: `name`, `category`, `equipment_needed` (optional) |
| DELETE | `/exercises/<id>` | Delete an exercise and its workout_exercises |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout. Body: at least one of `reps`, `sets`, `duration_seconds` |

Errors come back as JSON: `404` when something is not found, `400` when the data is not valid.

### Example

```bash
curl -X POST http://127.0.0.1:5000/workouts \
  -H "Content-Type: application/json" \
  -d '{"date": "2026-12-10", "duration_minutes": 40, "notes": "Arms"}'
```

## Validations

- **Table constraints**: unique exercise name, names and categories cannot be empty, `duration_minutes > 0`, reps/sets/duration cannot be negative
- **Model validations**: blank names/categories, non-positive workout duration, invalid dates and negative numbers are rejected
- **Schema validations**: required fields, valid date format, minimum values, and a workout exercise must have reps, sets or a duration
