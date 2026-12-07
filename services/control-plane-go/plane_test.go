package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestApproverLease(t *testing.T) {
	p := newPlane()
	mux := http.NewServeMux()
	mux.HandleFunc("POST /api/v1/jobs", p.createJob)
	mux.HandleFunc("POST /api/v1/jobs/lease", p.leaseRun)
	srv := httptest.NewServer(mux)
	defer srv.Close()

	req, _ := http.NewRequest(http.MethodPost, srv.URL+"/api/v1/jobs", nil)
	req.Header.Set("Authorization", "Bearer lab-analyst")
	res, err := http.DefaultClient.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer res.Body.Close()
	var created job
	if err := json.NewDecoder(res.Body).Decode(&created); err != nil {
		t.Fatal(err)
	}
	body, _ := json.Marshal(map[string]int{"id": created.ID})
	bad, _ := http.NewRequest(http.MethodPost, srv.URL+"/api/v1/jobs/lease", bytes.NewReader(body))
	bad.Header.Set("Authorization", "Bearer lab-analyst")
	badRes, _ := http.DefaultClient.Do(bad)
	if badRes.StatusCode != http.StatusForbidden {
		t.Fatalf("analyst leased: %d", badRes.StatusCode)
	}
	ok, _ := http.NewRequest(http.MethodPost, srv.URL+"/api/v1/jobs/lease", bytes.NewReader(body))
	ok.Header.Set("Authorization", "Bearer lab-approver")
	okRes, _ := http.DefaultClient.Do(ok)
	if okRes.StatusCode != http.StatusOK {
		t.Fatalf("approver lease %d", okRes.StatusCode)
	}
}
