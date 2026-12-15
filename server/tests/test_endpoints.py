class TestWorkouts:
    def test_get_workouts(self, client, sample):
        response = client.get('/workouts')
        assert response.status_code == 200
        assert len(response.json) == 1

    def test_get_workout_includes_exercise_details(self, client, sample):
        response = client.get(f'/workouts/{sample["workout"].id}')
        assert response.status_code == 200
        item = response.json['workout_exercises'][0]
        assert item['exercise']['name'] == 'Squat'
        assert item['reps'] == 10
        assert item['sets'] == 3

    def test_get_workout_not_found(self, client):
        assert client.get('/workouts/999').status_code == 404

    def test_create_workout(self, client):
        response = client.post('/workouts', json={
            'date': '2026-12-10', 'duration_minutes': 40, 'notes': 'Arms'})
        assert response.status_code == 201
        assert response.json['duration_minutes'] == 40

    def test_create_workout_bad_data(self, client):
        response = client.post('/workouts', json={'date': 'nope', 'duration_minutes': 0})
        assert response.status_code == 400
        assert 'errors' in response.json

    def test_delete_workout(self, client, sample):
        response = client.delete(f'/workouts/{sample["workout"].id}')
        assert response.status_code == 200
        assert client.get(f'/workouts/{sample["workout"].id}').status_code == 404

    def test_delete_workout_not_found(self, client):
        assert client.delete('/workouts/999').status_code == 404


class TestExercises:
    def test_get_exercises(self, client, sample):
        response = client.get('/exercises')
        assert response.status_code == 200
        assert len(response.json) == 2

    def test_get_exercise_includes_workouts(self, client, sample):
        response = client.get(f'/exercises/{sample["squat"].id}')
        assert response.status_code == 200
        assert response.json['workout_exercises'][0]['workout']['id'] == sample['workout'].id

    def test_get_exercise_not_found(self, client):
        assert client.get('/exercises/999').status_code == 404

    def test_create_exercise(self, client):
        response = client.post('/exercises', json={
            'name': 'Lunge', 'category': 'Strength', 'equipment_needed': False})
        assert response.status_code == 201
        assert response.json['name'] == 'Lunge'

    def test_create_exercise_missing_fields(self, client):
        assert client.post('/exercises', json={'name': 'Lunge'}).status_code == 400

    def test_create_exercise_duplicate_name(self, client, sample):
        response = client.post('/exercises', json={'name': 'Squat', 'category': 'Strength'})
        assert response.status_code == 400

    def test_delete_exercise(self, client, sample):
        response = client.delete(f'/exercises/{sample["squat"].id}')
        assert response.status_code == 200
        assert client.get(f'/exercises/{sample["squat"].id}').status_code == 404

    def test_delete_exercise_removes_it_from_workouts(self, client, sample):
        client.delete(f'/exercises/{sample["squat"].id}')
        workout = client.get(f'/workouts/{sample["workout"].id}').json
        assert workout['workout_exercises'] == []


class TestAddExerciseToWorkout:
    def url(self, sample):
        return f'/workouts/{sample["workout"].id}/exercises/{sample["plank"].id}/workout_exercises'

    def test_add_exercise_to_workout(self, client, sample):
        response = client.post(self.url(sample), json={'duration_seconds': 60})
        assert response.status_code == 201
        assert response.json['duration_seconds'] == 60
        workout = client.get(f'/workouts/{sample["workout"].id}').json
        assert len(workout['workout_exercises']) == 2

    def test_add_needs_reps_sets_or_duration(self, client, sample):
        assert client.post(self.url(sample), json={}).status_code == 400

    def test_add_negative_numbers_rejected(self, client, sample):
        assert client.post(self.url(sample), json={'reps': -5}).status_code == 400

    def test_add_workout_not_found(self, client, sample):
        url = f'/workouts/999/exercises/{sample["plank"].id}/workout_exercises'
        assert client.post(url, json={'reps': 5}).status_code == 404

    def test_add_exercise_not_found(self, client, sample):
        url = f'/workouts/{sample["workout"].id}/exercises/999/workout_exercises'
        assert client.post(url, json={'reps': 5}).status_code == 404
