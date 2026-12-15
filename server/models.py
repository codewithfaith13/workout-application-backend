from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates
from sqlalchemy import CheckConstraint
from datetime import date
from marshmallow import Schema, fields, validate, validates as validates_field, validates_schema, ValidationError
from sqlalchemy.ext.associationproxy import association_proxy
db = SQLAlchemy()


class Exercise(db.Model):
    __tablename__ = 'exercises'
    __table_args__ = (
        CheckConstraint('length(name) > 0', name='ck_exercise_name_not_empty'),
        CheckConstraint('length(category) > 0', name='ck_exercise_category_not_empty'),
    )

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False, unique=True)
    category = db.Column(db.String, nullable=False)
    equipment_needed = db.Column(db.Boolean, default=False)

    # deleting an exercise also deletes its workout_exercises rows
    workout_exercises = db.relationship(
        'WorkoutExercise', back_populates='exercise', cascade='all, delete-orphan')
    # shortcut to get the workouts this exercise is part of
    workouts = association_proxy('workout_exercises', 'workout')

    @validates('name')
    def validate_name(self, key, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Exercise name cannot be empty')
        return value.strip()

    @validates('category')
    def validate_category(self, key, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Exercise category cannot be empty')
        return value.strip()

    def __repr__(self):
        return f'<Exercise {self.id}: {self.name}>'


class Workout(db.Model):
    __tablename__ = 'workouts'
    __table_args__ = (
        CheckConstraint('duration_minutes > 0', name='ck_workout_duration_positive'),
    )

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)

    # deleting a workout also deletes its workout_exercises rows
    workout_exercises = db.relationship(
        'WorkoutExercise', back_populates='workout', cascade='all, delete-orphan')
    # shortcut to get the exercises in this workout
    exercises = association_proxy('workout_exercises', 'exercise')

    @validates('date')
    def validate_date(self, key, value):
        if not isinstance(value, date):
            raise ValueError('Workout date must be a valid date')
        return value

    @validates('duration_minutes')
    def validate_duration(self, key, value):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError('duration_minutes must be a whole number greater than 0')
        return value

    def __repr__(self):
        return f'<Workout {self.id}: {self.date}>'


class WorkoutExercise(db.Model):
    __tablename__ = 'workout_exercises'
    __table_args__ = (
        CheckConstraint('reps >= 0', name='ck_workout_exercise_reps_not_negative'),
        CheckConstraint('sets >= 0', name='ck_workout_exercise_sets_not_negative'),
        CheckConstraint('duration_seconds >= 0', name='ck_workout_exercise_duration_not_negative'),
    )

    id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey('workouts.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    reps = db.Column(db.Integer)
    sets = db.Column(db.Integer)
    duration_seconds = db.Column(db.Integer)

    workout = db.relationship('Workout', back_populates='workout_exercises')
    exercise = db.relationship('Exercise', back_populates='workout_exercises')

    @validates('date')
    def validate_date(self, key, value):
        if not isinstance(value, date):
            raise ValueError('Workout date must be a valid date')
        return value

    @validates('duration_minutes')
    def validate_duration(self, key, value):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError('duration_minutes must be a whole number greater than 0')
        return value

    @validates('reps', 'sets', 'duration_seconds')
    def validate_numbers(self, key, value):
        # these are optional, but if given they must be 0 or more
        if value is None:
            return value
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            raise ValueError(f'{key} must be a whole number of 0 or more')
        return value

    def __repr__(self):
        return f'<WorkoutExercise {self.id}: workout {self.workout_id}, exercise {self.exercise_id}>'


# ---------- Marshmallow schemas ----------

class ExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    category = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    equipment_needed = fields.Bool(load_default=False)
    # only shows up when we dump a single exercise
    workout_exercises = fields.Nested(
        'WorkoutExerciseSchema', many=True, dump_only=True,
        only=('id', 'reps', 'sets', 'duration_seconds', 'workout'))

    @validates_field('name')
    def validate_name(self, value):
        if not value.strip():
            raise ValidationError('Name cannot be blank.')

    @validates_field('category')
    def validate_category(self, value):
        if not value.strip():
            raise ValidationError('Category cannot be blank.')


class WorkoutSchema(Schema):
    id = fields.Int(dump_only=True)
    date = fields.Date(required=True)
    duration_minutes = fields.Int(required=True, strict=True, validate=validate.Range(min=1))
    notes = fields.Str(allow_none=True)
    # only shows up when we dump a single workout
    workout_exercises = fields.Nested(
        'WorkoutExerciseSchema', many=True, dump_only=True,
        only=('id', 'reps', 'sets', 'duration_seconds', 'exercise'))


class WorkoutExerciseSchema(Schema):
    id = fields.Int(dump_only=True)
    workout_id = fields.Int(dump_only=True)
    exercise_id = fields.Int(dump_only=True)
    reps = fields.Int(strict=True, allow_none=True, validate=validate.Range(min=0))
    sets = fields.Int(strict=True, allow_none=True, validate=validate.Range(min=0))
    duration_seconds = fields.Int(strict=True, allow_none=True, validate=validate.Range(min=0))
    workout = fields.Nested(WorkoutSchema, dump_only=True, exclude=('workout_exercises',))
    exercise = fields.Nested(ExerciseSchema, dump_only=True, exclude=('workout_exercises',))

    @validates_schema
    def check_something_was_given(self, data, **kwargs):
        # a workout exercise needs at least reps, sets or a duration
        if data.get('reps') is None and data.get('sets') is None and data.get('duration_seconds') is None:
            raise ValidationError('Give at least one of reps, sets or duration_seconds.')


exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True, exclude=('workout_exercises',))
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True, exclude=('workout_exercises',))
workout_exercise_schema = WorkoutExerciseSchema()
