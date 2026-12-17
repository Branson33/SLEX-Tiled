package main

import (
	"errors"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

type fakeDownloadTransport func(*http.Request) (*http.Response, error)

func (f fakeDownloadTransport) RoundTrip(req *http.Request) (*http.Response, error) { return f(req) }

const testCatalogURL = "https://raw.githubusercontent.com/Branson33/SLEX-Tiled/channels/channels.json"

func TestDownloadHostAndLimits(t *testing.T) {
	const secret = "private-test-query"
	const signed = "https://release-assets.githubusercontent.com/payload?token=" + secret
	const moved = "https://objects.githubusercontent.com:443/file"
	const release = "https://github.com/Branson33/SLEX-Tiled/releases/download/example/SLEX-Game.zip"
	for _, tc := range []struct {
		name      string
		address   string
		redirects []string
		status    int
		length    int64
		body      string
		want      string
	}{
		{"catalog", testCatalogURL, nil, 200, 3, "abc", ""},
		{"signed", release, []string{signed}, 200, -1, "abc", ""},
		{"two redirects", release, []string{signed, moved}, 200, 3, "abc", ""},
		{"three redirects", release, []string{signed, moved, signed}, 200, -1, "abc", "Too many redirects"},
		{"downgrade", release, []string{"http://github.com/"}, 200, -1, "abc", "Unexpected download address"},
		{"offsite", release, []string{"https://github.com.example.org/file"}, 200, -1, "abc", "Unexpected download address"},
		{"userinfo", release, []string{"https://a:b@github.com/download"}, 200, -1, "abc", "Unexpected download address"},
		{"port", release, []string{"https://github.com:444/"}, 200, -1, "abc", "Unexpected download address"},
		{"declared size", release, nil, 200, 4, "abcd", "exceeds"},
		{"chunked size", release, nil, 200, -1, "abcd", "exceeds"},
		{"empty", release, nil, 200, -1, "", "Incomplete"},
		{"truncated", release, nil, 200, 3, "ab", "Incomplete"},
		{"partial", release, nil, 206, 2, "ab", "206"},
		{"absent", release, nil, 404, 0, "", "not found"},
		{"rate limit", release, nil, 429, 0, "", "rate-limited"},
		{"connection error", release, []string{signed}, 0, 0, "", "reach GitHub"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			hops := 0
			tr := fakeDownloadTransport(func(req *http.Request) (*http.Response, error) {
				if req.Method != "GET" || req.Header.Get("Referer") != "" || req.Header.Get("Authorization") != "" || req.Header.Get("Cookie") != "" || !allowedDownload(req.URL) {
					t.Fatal("unexpected request credentials, headers or address")
				}
				r := &http.Response{StatusCode: tc.status, ContentLength: tc.length, Body: io.NopCloser(strings.NewReader(tc.body)), Header: make(http.Header)}
				if hops < len(tc.redirects) {
					r.StatusCode = 302
					r.Header.Set("Location", tc.redirects[hops])
					hops++
				} else if tc.status == 0 {
					return nil, errors.New(secret)
				}
				return r, nil
			})
			dst := filepath.Join(t.TempDir(), "test.bin")
			err := downloadVia(tr, tc.address, dst, 3)
			if tc.want != "" {
				if err == nil || !strings.Contains(err.Error(), tc.want) || strings.Contains(err.Error(), secret) {
					t.Fatalf("unexpected error %v", err)
				}
				if _, e := os.Stat(dst); !os.IsNotExist(e) {
					t.Fatal("failed download left a partial file")
				}
				return
			}
			if err != nil {
				t.Fatal(err)
			}
			b, e := os.ReadFile(dst)
			if e != nil || string(b) != tc.body {
				t.Fatal("incorrect content")
			}
		})
	}
}

func TestDownloadPreflight(t *testing.T) {
	stop := fakeDownloadTransport(func(*http.Request) (*http.Response, error) { t.Fatal("network must not be contacted"); return nil, nil })
	dst := filepath.Join(t.TempDir(), "old")
	for _, bad := range []string{"http://github.com", "https://a@raw.githubusercontent.com", "https://github.com:8443/x", "https://github.com.evil.test", "https://github.com./x", "https://github.com#x", "file:///test"} {
		if downloadVia(stop, bad, dst, 8) == nil {
			t.Fatal("invalid URL accepted")
		}
	}
	for _, limit := range []int64{0, -1, 256<<20 + 1} {
		if downloadVia(stop, testCatalogURL, dst, limit) == nil {
			t.Fatal("invalid limit")
		}
	}
	if err := os.WriteFile(dst, []byte("stay"), 0600); err != nil {
		t.Fatal(err)
	}
	tr := fakeDownloadTransport(func(*http.Request) (*http.Response, error) {
		return &http.Response{StatusCode: 200, ContentLength: 3, Body: io.NopCloser(strings.NewReader("new"))}, nil
	})
	if downloadVia(tr, testCatalogURL, dst, 3) == nil {
		t.Fatal("overwrote existing file")
	}
	b, err := os.ReadFile(dst)
	if err != nil || string(b) != "stay" {
		t.Fatal("changed existing file")
	}
}

func TestCatalogDownloadLive(t *testing.T) {
	if os.Getenv("SLEX_NETWORK_TEST") != "1" {
		t.Skip("offline suite")
	}
	dst := filepath.Join(t.TempDir(), "catalog.json")
	if err := download(testCatalogURL, dst, 1<<20); err != nil {
		t.Fatal(err)
	}
	body, err := os.ReadFile(dst)
	if err != nil || !strings.Contains(string(body), "\"builds\"") {
		t.Fatal("expected a published catalog")
	}
}
