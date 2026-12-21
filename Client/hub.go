package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

const generation = 10500
const maxPatch = 24 << 20

type hubRelease struct {
	Build              int
	Patch, Hub, Helper string
}

func (m hubRelease) valid() bool {
	if m.Build < generation || m.Build > 99999999 {
		return false
	}
	for _, d := range []string{m.Patch, m.Hub, m.Helper} {
		if _, e := hex.DecodeString(d); e != nil || len(d) != 64 || strings.ToLower(d) != d {
			return false
		}
	}
	return true
}

func sum(b []byte) string { return fmt.Sprintf("%x", sha256.Sum256(b)) }

func getHubFile(url string, limit int64) ([]byte, error) {
	dir, e := os.MkdirTemp("", "slex-launcher-")
	if e != nil {
		return nil, e
	}
	defer os.RemoveAll(dir)
	p := filepath.Join(dir, "download")
	if e = download(url, p, limit); e != nil {
		return nil, e
	}
	return os.ReadFile(p)
}

func pairPath(client string, m hubRelease) string {
	return filepath.Join(client, fmt.Sprintf("Hub-%d-%s", m.Build, m.Patch[:12]))
}

func checkPair(dir string, m hubRelease) error {
	if !m.valid() || folder(dir) != nil || folder(filepath.Join(dir, "Client")) != nil {
		return errors.New("invalid launcher directory")
	}
	for name, d := range map[string]string{"SLEX Tiled.exe": m.Hub, "Client/Update.exe": m.Helper} {
		p := filepath.Join(dir, name)
		if err := regularFile(p); err != nil {
			return err
		}
		f, e := os.Open(p)
		if e != nil {
			return e
		}
		b, e := io.ReadAll(io.LimitReader(f, maxPatch+1))
		f.Close()
		if e != nil || len(b) > maxPatch || sum(b) != d {
			return errors.New("launcher verification failed")
		}
	}
	return nil
}

func stagePair(client string, m hubRelease, b []byte) error {
	if !m.valid() || len(b) > maxPatch || sum(b) != m.Patch {
		return errors.New("invalid patch digest")
	}
	z, e := zip.NewReader(bytes.NewReader(b), int64(len(b)))
	if e != nil {
		return e
	}
	dir, e := os.MkdirTemp(client, ".incoming-")
	if e != nil {
		return e
	}
	defer os.RemoveAll(dir)
	if e = os.Mkdir(filepath.Join(dir, "Client"), 0700); e != nil {
		return e
	}
	seen := map[string]bool{}
	for _, f := range z.File {
		if seen[f.Name] || !f.Mode().IsRegular() || (f.Name != "SLEX Tiled.exe" && f.Name != "Client/Update.exe" && f.Name != "Client/GO-LICENSE.txt") {
			return errors.New("unexpected patch member")
		}
		seen[f.Name] = true
		r, e := f.Open()
		if e != nil {
			return e
		}
		data, e := io.ReadAll(io.LimitReader(r, maxPatch+1))
		r.Close()
		if e != nil || len(data) > maxPatch {
			return errors.New("damaged patch")
		}
		if e = os.WriteFile(filepath.Join(dir, f.Name), data, 0700); e != nil {
			return e
		}
	}
	if e = checkPair(dir, m); e != nil {
		return e
	}
	return os.Rename(dir, pairPath(client, m))
}

func selectHub(client string, cached hubRelease, next hubRelease, fetch func(string, int64) ([]byte, error)) (hubRelease, error) {
	if !next.valid() || next.Build < cached.Build || (next.Build == cached.Build && next != cached) {
		return cached, errors.New("stale or invalid launcher feed")
	}
	if next.Build == generation {
		return next, nil
	}
	dir := pairPath(client, next)
	if checkPair(dir, next) != nil {
		url := fmt.Sprintf("https://github.com/%s/releases/download/launcher-%d.%d.%d/SLEX-Tiled-%d.%d.%d-Launcher-Patch.zip", repository, next.Build/10000, next.Build/100%100, next.Build%100, next.Build/10000, next.Build/100%100, next.Build%100)
		b, e := fetch(url, maxPatch)
		if e != nil {
			return cached, e
		}
		if e = stagePair(client, next, b); e != nil {
			return cached, e
		}
	}
	if err := checkPair(dir, next); err != nil {
		return cached, err
	}
	data, _ := json.Marshal(next)
	if err := writeState(client, "active.json", string(data)); err != nil {
		return cached, err
	}
	return next, nil
}

func startupHub(root string) string {
	client := filepath.Join(root, "Client")
	if folder(client) != nil {
		return ""
	}
	var cached, next hubRelease
	if v, e := readSmall(filepath.Join(client, "active.json"), 1024); e == nil && json.Unmarshal([]byte(v), &cached) == nil && cached.valid() {
		// Only use cached executables after rechecking both files.
	} else {
		cached = hubRelease{}
	}
	fmt.Println("Checking launcher updates ...")
	b, e := getHubFile("https://raw.githubusercontent.com/"+repository+"/launcher-feed/launcher.json", 1024)
	if e == nil {
		e = json.Unmarshal(b, &next)
	}
	if e == nil {
		cached, e = selectHub(client, cached, next, getHubFile)
	}
	if e != nil {
		fmt.Println("Launcher check unavailable. Keeping installed version.", e)
	}
	if cached.Build > generation && cached.valid() {
		dir := pairPath(client, cached)
		if checkPair(dir, cached) == nil {
			return filepath.Join(dir, "SLEX Tiled.exe")
		}
	}
	return ""
}

func launchHub(root, exe string) bool {
	cmd := exec.Command(exe)
	cmd.Dir = root
	if err := cmd.Start(); err != nil {
		fmt.Println("Using original launcher.", err)
		return false
	}
	cmd.Process.Release()
	return true
}

