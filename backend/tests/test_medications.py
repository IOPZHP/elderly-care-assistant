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

def fetch_json(url):
    response = client.get(url)
    assert response.status_code == 200
    return response.json()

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
    assert response.status_code == 422

    data = response.json()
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

def test_update_med(restore_meds):
    url = "/medications/2"
    payload = {"name": "Ibuprofen"}
    response = client.patch(url, json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 2
    assert data["name"] == "Ibuprofen"

    get_response = client.get(url)
    assert get_response.status_code == 200
    get_data = get_response.json()
    assert get_data == data

    url2 = "/medications/1"
    get_response1 = client.get(url2)
    assert get_response1.status_code == 200
    get_data1 = get_response1.json()
    assert get_data1 == {"id": 1, "name": "Aspirin"}

def test_update_med_not_found(restore_meds):
    get_url = "/medications"
    get_response = client.get(get_url)
    assert get_response.status_code == 200
    before = get_response.json()

    url = "/medications/999"
    payload = {"name": "Ibuprofen"}
    response = client.patch(url, json=payload)
    assert response.status_code == 404
    data = response.json()        
    assert data["detail"] == "Medication not found"

    get_response1 = client.get(get_url)
    assert get_response1.status_code == 200
    after = get_response1.json()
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
    
    before_response = client.get(url)
    assert before_response.status_code == 200
    before = before_response.json()
    
    payload = {}
    response = client.patch(url, json=payload)
    assert response.status_code == 200
    data = response.json()    
    assert data == before

    after_response = client.get(url)
    assert after_response.status_code == 200
    after = after_response.json()
    assert after == before

@pytest.mark.parametrize("med_name", [None, "", " "])
def test_update_med_invalid_name(restore_meds, med_name):
    url = "/medications/1"
    
    before_response = client.get(url)
    assert before_response.status_code == 200
    before = before_response.json()
    
    payload = {"name": med_name}
    response = client.patch(url, json=payload)
    assert response.status_code == 422
    data = response.json()
    assert len(data["detail"]) == 1
    assert data["detail"][0]["type"] == "value_error"
    assert data["detail"][0]["loc"] == ["body","name"]

    after_response = client.get(url)
    assert after_response.status_code == 200
    after = after_response.json()
    assert after == before

def test_update_med_idempotency(restore_meds):
    url = "/medications/2"
    payload = {"name": "Ibuprofen"}
    response = client.patch(url, json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 2
    assert data["name"] == "Ibuprofen"
    get_response = client.get(url)
    assert get_response.status_code == 200
    get_data = get_response.json()
    assert get_data == data

    get_url = "/medications"
    idem_response = client.get(get_url)
    assert idem_response.status_code == 200
    before = idem_response.json()

    for _ in range(2):
        response = client.patch(url, json=payload)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == 2
        assert data["name"] == "Ibuprofen"
        get_response = client.get(url)
        assert get_response.status_code == 200
        get_data = get_response.json()
        assert get_data == data

        get_url = "/medications"
        idem_response = client.get(get_url)
        assert idem_response.status_code == 200
        after = idem_response.json()
        assert before == after