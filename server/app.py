import os

from flask import Flask, make_response, jsonify, request
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from flask_migrate import Migrate

from models import *

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URI', 'sqlite:///app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

migrate = Migrate(app, db)

db.init_app(app)



def error(message, status):
    return make_response(jsonify({'error': message}), status)


@app.route('/')
def index():
    return make_response(jsonify({'message': 'Workout API is running'}), 200)


# ---------- Workouts ----------

@app.route('/workouts', methods=['GET'])
def get_workouts():
    workouts = Workout.query.all()
    return make_response(jsonify(workouts_schema.dump(workouts)), 200)


@app.route('/workouts/<int:id>', methods=['GET'])
def get_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return error('Workout not found', 404)
    return make_response(jsonify(workout_schema.dump(workout)), 200)


@app.route('/workouts', methods=['POST'])
def create_workout():
    try:
        data = workout_schema.load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return make_response(jsonify({'errors': err.messages}), 400)

    try:
        workout = Workout(**data)
        db.session.add(workout)
        db.session.commit()
    except (ValueError, IntegrityError) as err:
        db.session.rollback()
        return error(str(err), 400)

    return make_response(jsonify(workout_schema.dump(workout)), 201)


@app.route('/workouts/<int:id>', methods=['DELETE'])
def delete_workout(id):
    workout = db.session.get(Workout, id)
    if not workout:
        return error('Workout not found', 404)
    # its workout_exercises are deleted too because of the cascade
    db.session.delete(workout)
    db.session.commit()
    return make_response(jsonify({'message': 'Workout deleted'}), 200)


# ---------- Exercises ----------

@app.route('/exercises', methods=['GET'])
def get_exercises():
    exercises = Exercise.query.all()
    return make_response(jsonify(exercises_schema.dump(exercises)), 200)


@app.route('/exercises/<int:id>', methods=['GET'])
def get_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error('Exercise not found', 404)
    return make_response(jsonify(exercise_schema.dump(exercise)), 200)


@app.route('/exercises', methods=['POST'])
def create_exercise():
    try:
        data = exercise_schema.load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return make_response(jsonify({'errors': err.messages}), 400)

    try:
        exercise = Exercise(**data)
        db.session.add(exercise)
        db.session.commit()
    except ValueError as err:
        db.session.rollback()
        return error(str(err), 400)
    except IntegrityError:
        db.session.rollback()
        return error('An exercise with that name already exists', 400)

    return make_response(jsonify(exercise_schema.dump(exercise)), 201)


@app.route('/exercises/<int:id>', methods=['DELETE'])
def delete_exercise(id):
    exercise = db.session.get(Exercise, id)
    if not exercise:
        return error('Exercise not found', 404)
    # its workout_exercises are deleted too because of the cascade
    db.session.delete(exercise)
    db.session.commit()
    return make_response(jsonify({'message': 'Exercise deleted'}), 200)


# ---------- Add an exercise to a workout ----------

@app.route('/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises', methods=['POST'])
def add_exercise_to_workout(workout_id, exercise_id):
    workout = db.session.get(Workout, workout_id)
    if not workout:
        return error('Workout not found', 404)
    exercise = db.session.get(Exercise, exercise_id)
    if not exercise:
        return error('Exercise not found', 404)

    try:
        data = workout_exercise_schema.load(request.get_json(silent=True) or {})
    except ValidationError as err:
        return make_response(jsonify({'errors': err.messages}), 400)

    try:
        link = WorkoutExercise(workout=workout, exercise=exercise, **data)
        db.session.add(link)
        db.session.commit()
    except (ValueError, IntegrityError) as err:
        db.session.rollback()
        return error(str(err), 400)

    return make_response(jsonify(workout_exercise_schema.dump(link)), 201)

if __name__ == '__main__':
    app.run(port=5555, debug=True)
