

meds_list = [
    {"id": 1, "name":"Aspirin"},
    {"id": 2, "name": "Metformin"}
]

#兼容存在 ID 空缺的初始数据
last_med_id = max((med["id"] for med in meds_list), default=0)