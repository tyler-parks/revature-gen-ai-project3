from fastapi.testclient import TestClient

from app.main import app

# Create a TestClient so we can test our routes with HTTP requests
# Notice we're wrapping app from main.py with this
client = TestClient(app)

# This test suite tests planet routes. We'll see a green test, red test, and a mocked test
# Green test - test that the function behaves as expect with valid input
# Red test - test that the function raises the appropriate exception etc. with INVALID input
# Mocked test - We'll use a "mock" for the planet database so we don't manipulate real data


# Green test for getting all planets
def test_get_all_planets_success():
    # Send a GET request to get all planets
    response = client.get("/planets/")

    # Assert that the response is what we expect
    assert response.status_code == 200

    # Parse the JSON response body
    data = response.json()

    # Should return a dictionary with planet IDs as keys
    assert isinstance(data, dict)
    assert len(data) == 8  # We have 8 planets in our database

    # Check that Earth is in the response
    assert data["3"]["name"] == "Earth"


# Green test for getting a random planet
def test_get_random_planet_success():
    # Send a GET request to get a random planet
    response = client.get("/planets/random")

    # Assert that the response is what we expect
    assert response.status_code == 200

    # Parse the JSON response body
    data = response.json()

    # Should return a planet object
    assert "name" in data
    assert "description" in data
    assert "distance_from_sun" in data


# Green test for getting a specific planet by ID
def test_get_planet_success():
    # Send a GET request to get Earth (ID 3)
    response = client.get("/planets/3")

    # Assert that the response is what we expect
    assert response.status_code == 200

    # Parse the JSON response body
    data = response.json()

    assert data["name"] == "Earth"
    assert data["moons"] == 1
    assert data["collectable_data"] == 1


# Red test for getting a planet that doesn't exist
def test_get_planet_not_found():
    # Send a GET request for a planet that doesn't exist
    response = client.get("/planets/999")

    # Assert the 404 status code and error message
    assert response.status_code == 404
    assert response.json()["message"] == "Planet with ID 999 not found."


# Green test for creating a new planet
def test_create_planet_success():
    # Send a POST request to create a planet
    response = client.post(
        "/planets/",
        json={
            "name": "Test Planet",
            "description": "A test planet for our testing purposes",
            "distance_from_sun": 1000.0,
            "diameter": 0.01,
            "moons": 2,
            "collectable_data": 10
        }
    )

    # Assert that the response is what we expect
    assert response.status_code == 201

    # Parse the JSON response body
    data = response.json()

    assert "message" in data
    assert data["message"] == "Test Planet successfully added to the database!"

    # Check the returned planet data
    planet = data["planet"]
    assert planet["name"] == "Test Planet"
    assert planet["id"] == 9  # Should be auto-assigned ID 9 (8 existing + 1)


# Green test for updating planet moons
def test_update_moons_success():
    # Send a PATCH request to update Mars moons (ID 4)
    response = client.patch("/planets/4/update_moons/3")

    # Assert that the response is what we expect
    assert response.status_code == 200

    # Parse the JSON response body
    data = response.json()

    assert "message" in data
    assert "moons" in data
    assert data["moons"] == 3


# Red test for updating moons on a planet that doesn't exist
def test_update_moons_not_found():
    # Send a PATCH request for a planet that doesn't exist
    response = client.patch("/planets/999/update_moons/5")

    # Assert the 404 status code and error message
    assert response.status_code == 404
    assert response.json()["message"] == "Planet with ID 999 not found."


# Green test for deleting a planet
def test_delete_planet_success():
    # First create a planet to delete
    create_response = client.post(
        "/planets/",
        json={
            "name": "Delete Me",
            "description": "A planet that will be deleted",
            "distance_from_sun": 2000.0,
            "diameter": 0.02,
            "moons": 0,
            "collectable_data": 5
        }
    )
    assert create_response.status_code == 201
    planet_id = create_response.json()["planet"]["id"]

    # Now delete the planet
    delete_response = client.delete(f"/planets/{planet_id}")

    # Assert that the response is what we expect
    assert delete_response.status_code == 200

    # Parse the JSON response body
    data = delete_response.json()

    assert "message" in data
    assert data["message"] == "Delete Me successfully deleted!"

    # Verify the planet was actually deleted
    get_response = client.get(f"/planets/{planet_id}")
    assert get_response.status_code == 404


# Red test for deleting a planet that doesn't exist
def test_delete_planet_not_found():
    # Send a DELETE request for a planet that doesn't exist
    response = client.delete("/planets/999")

    # Assert the 404 status code and error message
    assert response.status_code == 404
    assert response.json()["message"] == "Planet with ID 999 not found."


# NOTE on mocking: In a real app, we definitely don't always want to hit a real database
# Sometimes, we just want to test the logic AROUND the actual DB, without manipulating real data
# Libraries like unittest.mock or pytest-mock can help with this.

def test_get_all_planets_with_mock(mocker):
    # Mock the planet_database to be a simple dict with one planet
    mock_db = {
        1: {
            "id": 1,
            "name": "Mock Planet",
            "description": "A mocked planet",
            "distance_from_sun": 100.0,
            "diameter": 0.005,
            "moons": 1,
            "collectable_data": 10
        }
    }
    mocker.patch("app.routers.planets.planet_database", mock_db)

    # Send the GET request
    response = client.get("/planets/")

    assert response.status_code == 200

    data = response.json()

    # Should return our mocked database
    assert len(data) == 1
    assert data["1"]["name"] == "Mock Planet"