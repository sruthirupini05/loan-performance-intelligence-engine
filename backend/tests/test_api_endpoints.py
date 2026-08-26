def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "HEALTHY"

def test_datasets_endpoint(client):
    res = client.get("/api/datasets")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

def test_loans_and_explanation(client):
    res = client.get("/api/loans?page=1&limit=5")
    assert res.status_code == 200
    data = res.json()
    assert "loans" in data
    if len(data["loans"]) > 0:
        loan_id = data["loans"][0]["loan_id"]
        res_det = client.get(f"/api/loans/{loan_id}")
        assert res_det.status_code == 200
        assert res_det.json()["loan_id"] == loan_id
        
        # Test Reviewer Explain
        res_exp = client.post("/api/reviewer/explain", json={"loan_id": loan_id})
        assert res_exp.status_code == 200
        assert "executive_summary" in res_exp.json()

def test_scenarios_compare(client):
    res = client.get("/api/loans?page=1&limit=1")
    if res.status_code == 200 and len(res.json()["loans"]) > 0:
        loan_id = res.json()["loans"][0]["loan_id"]
        res_sc = client.post("/api/scenarios/compare", json={"loan_id": loan_id})
        assert res_sc.status_code == 200
        assert "comparison_table" in res_sc.json()
        assert len(res_sc.json()["comparison_table"]) == 4

def test_monitoring_and_audit(client):
    res_mon = client.get("/api/monitoring/drift")
    assert res_mon.status_code == 200
    assert "population_stability_index" in res_mon.json()
    
    res_aud = client.get("/api/audit")
    assert res_aud.status_code == 200
    assert isinstance(res_aud.json(), list)
