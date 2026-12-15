import pytest
from datetime import date
from sqlalchemy.exc import IntegrityError

from models import db, Exercise, Workout, WorkoutExercise


class TestModelValidations:
    def test_exercise_name_cannot_be_blank(self, app):
        with pytest.raises(ValueError):
            Exercise(name='   ', category='Core')

    def test_exercise_category_cannot_be_blank(self, app):
        with pytest.raises(ValueError):
            Exercise(name='Plank', category='')

    def test_workout_duration_must_be_positive(self, app):
        with pytest.raises(ValueError):
            Workout(date=date.today(), duration_minutes=0)

    def test_workout_date_must_be_a_date(self, app):
        with pytest.raises(ValueError):
            Workout(date='tomorrow', duration_minutes=30)

    def test_workout_exercise_numbers_cannot_be_negative(self, app):
        with pytest.raises(ValueError):
            WorkoutExercise(reps=-1)
        with pytest.raises(ValueError):
            WorkoutExercise(sets=-2)
        with pytest.raises(ValueError):
            WorkoutExercise(duration_seconds=-30)


class TestTableConstraints:
    def test_exercise_name_must_be_unique(self, sample):
        db.session.add(Exercise(name='Squat', category='Strength'))
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()

    def test_workout_exercise_needs_a_workout(self, sample):
        db.session.add(WorkoutExercise(exercise_id=sample['squat'].id, reps=5))
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()


class TestRelationships:
    def test_workout_has_many_exercises(self, sample):
        assert [e.name for e in sample['workout'].exercises] == ['Squat']

    def test_exercise_has_many_workouts(self, sample):
        assert sample['squat'].workouts[0].id == sample['workout'].id

    def test_workout_exercise_belongs_to_both(self, sample):
        assert sample['link'].workout == sample['workout']
        assert sample['link'].exercise == sample['squat']

    def test_deleting_workout_deletes_its_workout_exercises(self, sample):
        db.session.delete(sample['workout'])
        db.session.commit()
        assert WorkoutExercise.query.count() == 0
        assert Exercise.query.count() == 2
