package main

import (
	"encoding/json"
	"log"
	"net/http"
	"sync"
	"time"
)

const notice = "SYNTHETIC_CONNECT_NOT_A_SPARK_CLUSTER"

type job struct {
	ID     int    `json:"id"`
	Status string `json:"status"`
	Owner  string `json:"owner"`
	Lease  int64  `json:"lease_until"`
}

type plane struct {
	mu     sync.Mutex
	seq    int
	jobs   map[int]*job
	tokens map[string]string
}

func newPlane() *plane {
	return &plane{
		jobs: map[int]*job{},
		tokens: map[string]string{
			"lab-analyst":  "analyst",
			"lab-engineer": "engineer",
			"lab-approver": "approver",
		},
	}
}

func (p *plane) auth(r *http.Request) (string, string, bool) {
	h := r.Header.Get("Authorization")
	if len(h) < 8 || h[:7] != "Bearer " {
		return "", "", false
	}
	tok := h[7:]
	role, ok := p.tokens[tok]
	return tok, role, ok
}

func (p *plane) createJob(w http.ResponseWriter, r *http.Request) {
	_, _, ok := p.auth(r)
	if !ok {
		http.Error(w, "lab bearer token required", http.StatusUnauthorized)
		return
	}
	p.mu.Lock()
	p.seq++
	item := &job{ID: p.seq, Status: "pending_approval", Owner: "", Lease: 0}
	p.jobs[item.ID] = item
	p.mu.Unlock()
	writeJSON(w, item)
}

func (p *plane) leaseRun(w http.ResponseWriter, r *http.Request) {
	tok, role, ok := p.auth(r)
	if !ok {
		http.Error(w, "lab bearer token required", http.StatusUnauthorized)
		return
	}
	if role != "approver" {
		http.Error(w, "only lab-approver may lease a run", http.StatusForbidden)
		return
	}
	var body struct {
		ID int `json:"id"`
	}
	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
		http.Error(w, "bad json", http.StatusBadRequest)
		return
	}
	p.mu.Lock()
	defer p.mu.Unlock()
	item, exists := p.jobs[body.ID]
	if !exists {
		http.Error(w, "not found", http.StatusNotFound)
		return
	}
	now := time.Now().Unix()
	if item.Owner != "" && item.Lease > now && item.Owner != tok {
		http.Error(w, "lease held", http.StatusConflict)
		return
	}
	item.Owner = tok
	item.Lease = now + 30
	item.Status = "leased"
	writeJSON(w, item)
}

func (p *plane) health(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, map[string]any{"status": "live", "notice": notice, "spark_connect": "not-run"})
}

func writeJSON(w http.ResponseWriter, v any) {
	w.Header().Set("Content-Type", "application/json")
	_ = json.NewEncoder(w).Encode(v)
}

func main() {
	p := newPlane()
	mux := http.NewServeMux()
	mux.HandleFunc("GET /health/live", p.health)
	mux.HandleFunc("POST /api/v1/jobs", p.createJob)
	mux.HandleFunc("POST /api/v1/jobs/lease", p.leaseRun)
	log.Println(notice, "control-plane :8780")
	log.Fatal(http.ListenAndServe("127.0.0.1:8780", mux))
}
