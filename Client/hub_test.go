package main

import (
	"archive/zip"
	"bytes"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestHubUpgrade(t *testing.T) {
	client := t.TempDir()
	var b bytes.Buffer
	z := zip.NewWriter(&b)
	for _, p := range []string{"SLEX Tiled.exe", "Client/Update.exe"} {
		f, _ := z.Create(p)
		f.Write([]byte(p))
	}
	z.Close()
	m := hubRelease{generation + 1, sum(b.Bytes()), sum([]byte("SLEX Tiled.exe")), sum([]byte("Client/Update.exe"))}
	none := hubRelease{}
	offline := func(string, int64) ([]byte, error) { return nil, errors.New("offline") }
	if _, e := selectHub(client, none, m, offline); e == nil {
		t.Fatal("accepted failed download")
	}
	if stagePair(client, m, b.Bytes()[:10]) == nil {
		t.Fatal("accepted interrupted file")
	}
	bad := m
	bad.Helper = bad.Hub
	if stagePair(client, bad, b.Bytes()) == nil {
		t.Fatal("accepted wrong helper")
	}
	if _, e := os.Stat(filepath.Join(client, "active.json")); !os.IsNotExist(e) {
		t.Fatal("activated incomplete pair")
	}
	got, e := selectHub(client, none, m, func(url string, _ int64) ([]byte, error) {
		if !strings.HasPrefix(url, "https://github.com/"+repository+"/releases/download/launcher-") {
			t.Fatal(url)
		}
		return b.Bytes(), nil
	})
	if e != nil || got != m {
		t.Fatal(got, e)
	}
	if _, e := selectHub(client, m, m, offline); e != nil {
		t.Fatal(e)
	}
	if _, e := selectHub(client, m, bad, offline); e == nil {
		t.Fatal("same-version replacement")
	}
	bad.Build = generation
	if _, e := selectHub(client, m, bad, offline); e == nil {
		t.Fatal("downgrade")
	}
	os.WriteFile(filepath.Join(pairPath(client, m), "SLEX Tiled.exe"), []byte("bad"), 0600)
	if checkPair(pairPath(client, m), m) == nil {
		t.Fatal("corruption")
	}
}
