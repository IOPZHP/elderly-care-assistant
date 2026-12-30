from fastapi.testclient import TestClient
from copy import deepcopy
from app.main import app
import pytest
import app.storage as storage

@pytest.fixture
def restore_meds():
    # Setup：深拷贝当前药品列表
    backup = deepcopy(storage.meds_list)
    backup_id = storage.last_med_id

    yield
    
    # Teardown：清空原列表并恢复备份数据
    storage.meds_list.clear()
    storage.meds_list.extend(backup)
    storage.last_med_id = backup_id

client = TestClient(app)

def _fetch_json(url, expected_status: int = 200):
    response = client.get(url)
    assert response.status_code == expected_status
    return response.json()

@pytest.mark.parametrize(
    "med_id, expected_name",
    [
        (1, "Aspirin"),
        (2, "Metformin"),
    ]
)
def test_get_med(med_id, expected_name):
    data = _fetch_json(f"/medications/{med_id}")

    assert data["id"] == med_id
    assert data["name"] == expected_name

@pytest.mark.parametrize("med_id", [999, 0, -1])
def test_get_med_not_found(med_id):
    data = _fetch_json(f"/medications/{med_id}", expected_status=404)
    
    assert data["detail"] == "Medication not found"

@pytest.mark.parametrize("med_id", ["abc"])
def test_get_med_invalid_id(med_id):
    data = _fetch_json(f"/medications/{med_id}", expected_status=422)
    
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
    
    retrieved_med = _fetch_json(url)
    assert retrieved_med == created_med

def test_delete_med(restore_meds):
    url = "/medications/1"
    
    delete_response = client.delete(url)
    assert delete_response.status_code == 204
    assert delete_response.content == b""

    get_data = _fetch_json(url, expected_status=404)
    assert get_data["detail"] == "Medication not found"

    url = "/medications/2"
    
    data = _fetch_json(url)
    assert data["id"] == 2
    assert data["name"] == "Metformin"

def test_update_med(restore_meds):
    url = "/medications/2"
    payload = {"name": "Ibuprofen"}
    response = client.patch(url, json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 2
    assert data["name"] == "Ibuprofen"

    get_data = _fetch_json(url)
    assert get_data == data

    url2 = "/medications/1"

    get_data1 = _fetch_json(url2)
    assert get_data1 == {"id": 1, "name": "Aspirin"}

def test_update_med_not_found(restore_meds):
    get_url = "/medications"
    before = _fetch_json(get_url)

    url = "/medications/999"
    payload = {"name": "Ibuprofen"}
    response = client.patch(url, json=payload)
    assert response.status_code == 404
    data = response.json()        
    assert data["detail"] == "Medication not found"

    after = _fetch_json(get_url)
    assert before == after

@pytest.mark.parametrize("med_id", ["abc"])
def test_update_med_invalid_id(restore_meds, med_id):
    url = f"/medications/{med_id}"
    payload = {"name": "Ibuprofen"}
    response = client.patch(url, json=payload)
    assert response.status_code == 422
    
    data = response.json()
    assert len(data["detail"]) == 1
    assert data["detail"][0]["type"] == "int_parsing"
    assert data["detail"][0]["loc"] == ["path","med_id"]

def test_update_med_empty_payload(restore_meds):
    url = "/medications/1"
    
    before = _fetch_json(url)
    
    payload = {}
    response = client.patch(url, json=payload)
    assert response.status_code == 200
    data = response.json()    
    assert data == before

    after = _fetch_json(url)
    assert after == before

@pytest.mark.parametrize("med_name", [None, "", " "])
def test_update_med_invalid_name(restore_meds, med_name):
    url = "/medications/1"
    
    before = _fetch_json(url)
    
    payload = {"name": med_name}
    response = client.patch(url, json=payload)
    assert response.status_code == 422
    data = response.json()
    assert len(data["detail"]) == 1
    assert data["detail"][0]["type"] == "value_error"
    assert data["detail"][0]["loc"] == ["body","name"]

    after = _fetch_json(url)
    assert after == before

def test_update_med_idempotency(restore_meds):
    url = "/medications/2"
    payload = {"name": "Ibuprofen"}
    get_url = "/medications" 
    baseline = None

    for i in range(3):
        response = client.patch(url, json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 2
        assert data["name"] == "Ibuprofen"
        get_data = _fetch_json(url)
        assert get_data == data
        
        current = _fetch_json(get_url)

        if i == 0:
            baseline = current
        else:
            assert current == baseline