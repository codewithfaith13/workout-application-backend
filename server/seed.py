#!/usr/bin/env python3

from datetime import date

from app import app
from models import *

with app.app_context():

    # clear old data first (join table first) so running this again never makes duplicates
    print('Clearing old data...')
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()
    db.session.commit()

    print('Adding exercises...')
    squat = Exercise(name='Squat', category='Strength', equipment_needed=True)
    pushup = Exercise(name='Push-up', category='Strength', equipment_needed=False)
    plank = Exercise(name='Plank', category='Core', equipment_needed=False)
    running = Exercise(name='Running', category='Cardio', equipment_needed=False)
    deadlift = Exercise(name='Deadlift', category='Strength', equipment_needed=True)
    yoga = Exercise(name='Yoga Flow', category='Flexibility', equipment_needed=False)
    db.session.add_all([squat, pushup, plank, running, deadlift, yoga])
    db.session.commit()

    print('Adding workouts...')
    w1 = Workout(date=date(2026, 12, 1), duration_minutes=45, notes='Leg day, felt strong')
    w2 = Workout(date=date(2026, 12, 3), duration_minutes=30, notes='Quick bodyweight session')
    w3 = Workout(date=date(2026, 12, 5), duration_minutes=60, notes='Cardio and stretching')
    db.session.add_all([w1, w2, w3])
    db.session.commit()

    print('Linking exercises to workouts...')
    links = [
        WorkoutExercise(workout=w1, exercise=squat, reps=10, sets=4),
        WorkoutExercise(workout=w1, exercise=deadlift, reps=8, sets=3),
        WorkoutExercise(workout=w1, exercise=plank, duration_seconds=60),
        WorkoutExercise(workout=w2, exercise=pushup, reps=15, sets=3),
        WorkoutExercise(workout=w2, exercise=plank, duration_seconds=45),
        WorkoutExercise(workout=w3, exercise=running, duration_seconds=1200),
        WorkoutExercise(workout=w3, exercise=yoga, duration_seconds=600),
    ]
    db.session.add_all(links)
    db.session.commit()

    print('Done seeding!')
