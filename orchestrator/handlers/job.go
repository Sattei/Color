package handlers

import (
	"encoding/json"
	"net/http"
	"strings"
	"sync"
	"time"
)

type JobRequest struct {
	VideoPath     string  `json:"video_path"`
	Preset        string  `json:"preset"`
	RefImagePath  string  `json:"ref_image_path"`
	PresetWeight  float64 `json:"preset_weight"`
	StyleStrength float64 `json:"style_strength"`
}

type Job struct {
	JobID         string  `json:"job_id"`
	Status        string  `json:"status"`
	Progress      float64 `json:"progress"`
	VideoPath     string  `json:"video_path"`
	Preset        string  `json:"preset"`
	RefImagePath  string  `json:"ref_image_path"`
	PresetWeight  float64 `json:"preset_weight"`
	StyleStrength float64 `json:"style_strength"`
}

var (
	jobStore   = make(map[string]Job)
	jobStoreMu sync.RWMutex
)

func JobHandler(w http.ResponseWriter, r *http.Request) {
	switch r.Method {
	case http.MethodGet:
		listJobs(w)
	case http.MethodPost:
		createJob(w, r)
	default:
		http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
	}
}

func createJob(w http.ResponseWriter, r *http.Request) {
	defer r.Body.Close()

	var req JobRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "invalid JSON body", http.StatusBadRequest)
		return
	}

	if strings.TrimSpace(req.VideoPath) == "" {
		http.Error(w, "video_path is required", http.StatusBadRequest)
		return
	}

	job := Job{
		JobID:         time.Now().UTC().Format("20060102T150405.000000000"),
		Status:        "queued",
		Progress:      0,
		VideoPath:     req.VideoPath,
		Preset:        req.Preset,
		RefImagePath:  req.RefImagePath,
		PresetWeight:  req.PresetWeight,
		StyleStrength: req.StyleStrength,
	}

	jobStoreMu.Lock()
	jobStore[job.JobID] = job
	jobStoreMu.Unlock()

	writeJSON(w, http.StatusAccepted, job)
}

func listJobs(w http.ResponseWriter) {
	jobStoreMu.RLock()
	jobs := make([]Job, 0, len(jobStore))
	for _, job := range jobStore {
		jobs = append(jobs, job)
	}
	jobStoreMu.RUnlock()

	writeJSON(w, http.StatusOK, map[string]any{
		"jobs":  jobs,
		"count": len(jobs),
	})
}

func writeJSON(w http.ResponseWriter, status int, payload any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	if err := json.NewEncoder(w).Encode(payload); err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
	}
}
