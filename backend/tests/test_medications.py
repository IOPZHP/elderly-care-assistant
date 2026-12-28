from fastapi.testclient import TestClient
from copy import deepcopy
from app.main import app, meds_list
import pytest
import app.main as main

@pytest.fixture
def restore_meds():
    # Setup：深拷贝当前药品列表
    backup = deepcopy(meds_list)
    backup_id = main.last_med_id

    yield
    
    # Teardown：清空原列表并恢复备份数据
    meds_list.clear()
    meds_list.extend(backup)
    main.last_med_id = backup_id

client = TestClient(app)

@pytest.mark.parametrize(
    "med_id, expected_name",
    [
        (1, "Aspirin"),
        (2, "Metformin"),
    ]
)
def test_get_med(med_id, expected_name):
    # Arrange
    url = f"/medications/{med_id}"
    # Act
    response = client.get(url)
    # Assert
    assert response.status_code == 200

    data = response.json()

    assert data["id"] == med_id
    assert data["name"] == expected_name

@pytest.mark.parametrize("med_id", [999, 0, -1])
def test_get_med_not_found(med_id):
    url = f"/medications/{med_id}"
    response = client.get(url)
    data = response.json()
    assert response.status_code == 404
    assert data["detail"] == "Medication not found"

@pytest.mark.parametrize("med_id", ["abc"])
def test_get_med_invalid_id(med_id):
    url = f"/medications/{med_id}"
    response = client.get(url)
    data = response.json()
    assert response.status_code == 422
    assert data["detail"][0]["type"] == "int_parsing"
    assert data["detail"][0]["loc"] == ["path","med_id"]

@pytest.mark.parametrize(
    "med_name",
    ["Ibuprofen", "Amoxicillin", "Paracetamol"]
)
def test_create_med(restore_meds, med_name):
    # Arrange
    url = "/medications"
    payload = {"name": med_name}
    # Act
    create_response = client.post(url, json=payload)
    # Assert
    assert create_response.status_code == 201
    
    created_med = create_response.json()
    assert created_med["id"] == 3
    assert created_med["name"] == med_name

    new_id = created_med["id"]
    url = f"/medications/{new_id}"
    get_response = client.get(url)
    assert get_response.status_code == 200

    retrieved_med = get_response.json()
    assert retrieved_med == created_med

def test_delete_med(restore_meds):
    url = "/medications/1"
    delete_response = client.delete(url)
    
    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_response1 = client.get(url)
    assert get_response1.status_code == 404
    assert get_response1.json()["detail"] == "Medication not found"

    url = "/medications/2"
    get_response2 = client.get(url)
    assert get_response2.status_code == 200
    data = get_response2.json()
    assert data["id"] == 2
    assert data["name"] == "Metformin"