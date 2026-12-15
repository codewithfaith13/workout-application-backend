import os
import sys
import tempfile

# tests use their own temporary database so app.db never gets touched
db_file = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
os.environ['DATABASE_URI'] = f'sqlite:///{db_file.name}'

# let the tests import app.py and models.py from the server folder
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from datetime import date

from app import app as flask_app
from models import db, Exercise, Workout, WorkoutExercise


@pytest.fixture
def app():
    flask_app.config['TESTING'] = True
    with flask_app.app_context():
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample(app):
    """One workout, two exercises, and one workout_exercise linking them."""
    squat = Exercise(name='Squat', category='Strength', equipment_needed=True)
    plank = Exercise(name='Plank', category='Core', equipment_needed=False)
    workout = Workout(date=date(2026, 12, 1), duration_minutes=45, notes='Test workout')
    db.session.add_all([squat, plank, workout])
    db.session.commit()
    link = WorkoutExercise(workout=workout, exercise=squat, reps=10, sets=3)
    db.session.add(link)
    db.session.commit()
    return {'workout': workout, 'squat': squat, 'plank': plank, 'link': link}
