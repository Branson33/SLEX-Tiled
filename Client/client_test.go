package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
)

const (
	bundledID = "20261217-183532-38f00bd5-5eb8f0"
	masterID  = "20261217-183536-ac175d59-b4546c"
	nextID    = "20261220-035200-13efc663-79de15"
	legacyID  = "20261217-092439-13efc660-be6b1e"
	feedRepo  = "Branson33/SLEX-Tiled"
)

// Exercise the whole client with real files and ZIPs. Only HTTP is simulated.
// Each temporary installation contains a character with the same filename.
type installFixture struct {
	t                  *testing.T
	root, games, state string
	manifest           Catalog
	blobs              map[string][]byte
	downloads          []string
}

func (f *installFixture) write(path, value string) {
	f.t.Helper()
	if err := os.WriteFile(path, []byte(value), 0600); err != nil {
		f.t.Fatal(err)
	}
}

func (f *installFixture) file(id, name string) string {
	return filepath.Join(f.games, id, "SLEX", name)
}

func (f *installFixture) expectFile(path, want string) {
	f.t.Helper()
	data, err := os.ReadFile(path)
	if err != nil || string(data) != want {
		f.t.Fatalf("%s: expected %q, got %q (%v)", path, want, data, err)
	}
}

func (f *installFixture) active(id string) {
	f.t.Helper()
	got, err := optional(filepath.Join(f.state, "CURRENT"), "original", 64)
	if err != nil || got != id {
		f.t.Fatalf("active game: expected %s, got %s (%v)", id, got, err)
	}
}

func newInstall(t *testing.T) *installFixture {
	t.Helper()
	root := filepath.Join(t.TempDir(), "SLEX test & Ω")
	f := &installFixture{
		t: t, root: root, games: filepath.Join(root, "Games"), state: filepath.Join(root, "Releases"),
		manifest: Catalog{Schema: 1, Epoch: 4, Stable: bundledID, Experimental: masterID, Withdrawn: []string{}, Promotions: []string{bundledID}, Builds: map[string]Build{}},
		blobs:    map[string][]byte{},
	}
	for _, p := range []string{filepath.Join(root, "Client"), f.file("original", "save"), f.state} {
		if err := os.MkdirAll(p, 0700); err != nil {
			t.Fatal(err)
		}
	}
	f.write(filepath.Join(root, "Client", "repository.txt"), feedRepo+"\r\n")
	f.add(bundledID, "official", "stable")
	f.add(masterID, "experimental", "experimental")
	f.write(f.file("original", "save/Hero"), "stable save")
	f.write(f.file("original", "defaults.nh"), "stable config")
	return f
}

func (f *installFixture) add(id, track, channel string) {
	f.t.Helper()
	b := Build{Revision: id[16:24] + strings.Repeat("a", 32), Port: strings.Repeat("b", 40), Track: track, Subject: "A test update"}
	if track == "official" {
		b.UpstreamTag = "slex-2.9.9"
		if id != bundledID {
			b.UpstreamTag = "slex-3.0.0"
		}
	}
	var buf bytes.Buffer
	z := zip.NewWriter(&buf)
	if _, err := z.Create("SLEX/save/"); err != nil {
		f.t.Fatal(err)
	}
	for _, name := range append(slices.Clone(runtimeNames), "defaults.nh", "Channel.txt") {
		data := id + " content"
		switch name {
		case "Revision.txt":
			data = b.Revision + "\r\n"
		case "BuildId.txt":
			data = id + "\n"
		case "Channel.txt":
			data = channel + "\r\n"
		}
		w, err := z.Create("SLEX/" + name)
		if err != nil {
			f.t.Fatal(err)
		}
		if _, err = w.Write([]byte(data)); err != nil {
			f.t.Fatal(err)
		}
		if id == bundledID {
			f.write(f.file("original", name), data)
		}
	}
	if err := z.Close(); err != nil {
		f.t.Fatal(err)
	}
	b.Bytes = int64(buf.Len())
	b.SHA256 = fmt.Sprintf("%x", sha256.Sum256(buf.Bytes()))
	f.manifest.Builds[id] = b
	f.blobs[id] = buf.Bytes()
}

func (f *installFixture) fetch(url, dst string, limit int64) error {
	if url == "https://raw.githubusercontent.com/"+feedRepo+"/channels/channels.json" {
		body, err := json.Marshal(f.manifest)
		if err != nil {
			return err
		}
		if limit != 1<<20 {
			f.t.Fatalf("unexpected manifest limit %d", limit)
		}
		return os.WriteFile(dst, body, 0600)
	}
	for id, blob := range f.blobs {
		if url == "https://github.com/"+feedRepo+"/releases/download/tiled-"+id+"/SLEX-Game.zip" {
			if limit != f.manifest.Builds[id].Bytes {
				f.t.Fatal("download ignored manifest size")
			}
			f.downloads = append(f.downloads, id)
			return os.WriteFile(dst, blob, 0600)
		}
	}
	f.t.Fatalf("unexpected client URL %q", url)
	return errors.New("invalid URL")
}

func (f *installFixture) action(ok bool, args ...string) {
	f.t.Helper()
	if err := run(f.root, args, f.fetch); (err == nil) != ok {
		f.t.Fatalf("action %v: expected success=%v, got %v", args, ok, err)
	}
	entries, err := os.ReadDir(f.games)
	if err != nil {
		f.t.Fatal(err)
	}
	for _, e := range entries {
		if e.Name() != "original" && !validID(e.Name()) {
			f.t.Fatalf("staging directory left behind: %s", e.Name())
		}
	}
}

func (f *installFixture) channel(name string) { f.write(filepath.Join(f.state, "CHANNEL"), name+"\n") }

func TestClientSwitchRecoverRollbackAndRecall(t *testing.T) {
	f := newInstall(t)
	f.action(true, "Update")
	f.active("original")
	if len(f.downloads) != 0 {
		t.Fatal("bundled build was downloaded again")
	}
	f.channel("experimental")
	f.active("original")
	f.action(true, "Update")
	f.active(masterID)
	if _, err := os.Stat(f.file(masterID, "save/Hero")); !os.IsNotExist(err) {
		t.Fatal("save copied across versions")
	}
	f.write(f.file(masterID, "save/Hero"), "master save")
	f.write(f.file(masterID, "defaults.nh"), "master config")
	f.action(false, "Recover", nextID)
	f.active(masterID)
	f.action(true, "Recover", masterID)
	f.active("original")
	f.action(true, "Update")
	f.active(masterID)
	f.add(nextID, "official", "stable")
	f.manifest.Epoch++
	f.manifest.Stable = nextID
	f.manifest.Promotions = append(f.manifest.Promotions, nextID)
	f.channel("stable")
	f.action(true, "Update")
	f.active(nextID)
	f.write(f.file(nextID, "save/Hero"), "new save")
	f.channel("experimental")
	f.action(true, "Update")
	f.active(masterID)
	f.action(true, "Rollback")
	f.active(nextID)
	f.action(true, "Update")
	f.active(masterID)
	f.manifest.Epoch++
	f.manifest.Withdrawn = []string{nextID}
	f.manifest.Stable = bundledID
	f.action(true, "Update")
	f.action(true, "Rollback")
	f.active("original")
	f.action(true, "Update")
	f.manifest.Epoch++
	f.manifest.Experimental = ""
	f.manifest.Withdrawn = append(f.manifest.Withdrawn, masterID)
	f.action(true, "Update")
	f.active("original")
	f.action(false, "Rollback")
	if !slices.Equal(f.downloads, []string{masterID, nextID}) {
		t.Fatalf("unexpected downloads %q", f.downloads)
	}
	f.expectFile(f.file("original", "save/Hero"), "stable save")
	f.expectFile(f.file("original", "defaults.nh"), "stable config")
	f.expectFile(f.file(masterID, "save/Hero"), "master save")
	f.expectFile(f.file(masterID, "defaults.nh"), "master config")
	f.expectFile(f.file(nextID, "save/Hero"), "new save")
}

func TestClientRefusesInvalidSelections(t *testing.T) {
	for _, scenario := range []string{"legacy", "unapproved", "wrong track", "review pending", "withdrawn", "wrong ZIP track", "corrupt archive", "invalid preference", "no release"} {
		t.Run(scenario, func(t *testing.T) {
			f := newInstall(t)
			switch scenario {
			case "legacy":
				f.add(legacyID, "", "experimental")
				f.manifest.Experimental = legacyID
				f.channel("experimental")
			case "unapproved":
				f.manifest.Promotions = []string{}
			case "wrong track":
				f.manifest.Experimental = bundledID
			case "review pending":
				b := f.manifest.Builds[bundledID]
				b.Review = 1
				f.manifest.Builds[bundledID] = b
			case "withdrawn":
				f.manifest.Withdrawn = []string{bundledID}
			case "wrong ZIP track":
				f.add(masterID, "experimental", "stable")
				f.channel("experimental")
			case "corrupt archive":
				f.blobs[masterID][0] ^= 1
				f.channel("experimental")
			case "invalid preference":
				f.channel("unstable")
			case "no release":
				f.manifest.Stable = ""
			}
			f.action(false, "Update")
			f.active("original")
			for _, id := range []string{masterID, legacyID} {
				if _, err := os.Lstat(filepath.Join(f.games, id)); !os.IsNotExist(err) {
					t.Fatal("invalid payload installed")
				}
			}
			f.expectFile(f.file("original", "save/Hero"), "stable save")
		})
	}
}

func TestClientCacheAndLock(t *testing.T) {
	f := newInstall(t)
	h, err := lockFile(filepath.Join(f.state, "update.lock"))
	if err != nil {
		t.Fatal(err)
	}
	defer h.Close()
	f.action(false, "Update")
	if err = h.Close(); err != nil {
		t.Fatal(err)
	}
	f.action(true, "Update")
	cache := filepath.Join(f.state, "channels.json")
	prior, err := os.ReadFile(cache)
	if err != nil {
		t.Fatal(err)
	}
	f.manifest.Epoch--
	f.action(false, "Update")
	f.manifest.Epoch++
	f.manifest.Experimental = ""
	f.action(false, "Update")
	f.manifest.Epoch++
	f.manifest.Experimental = masterID
	b := f.manifest.Builds[masterID]
	b.SHA256 = strings.Repeat("0", 64)
	f.manifest.Builds[masterID] = b
	f.action(false, "Update")
	f.expectFile(cache, string(prior))
	f.active("original")
}

func TestClientOfflineAndWithdrawnOriginal(t *testing.T) {
	f := newInstall(t)
	f.channel("experimental")
	f.action(true, "Update")
	f.manifest.Epoch++
	f.manifest.Withdrawn = []string{bundledID}
	f.manifest.Stable = ""
	f.action(true, "Update")
	f.active(masterID)
	// The full-release ID must also revoke its on-disk "original" alias.
	if err := run(f.root, []string{"Rollback"}, func(string, string, int64) error { t.Fatal("offline rollback used the network"); return nil }); err == nil {
		t.Fatal("offline rollback selected a withdrawn original game")
	}
	f.manifest.Epoch++
	f.manifest.Withdrawn = []string{}
	f.manifest.Stable = bundledID
	f.action(false, "Update")
	f.active(masterID)
}

func TestClientInterruptedTransfer(t *testing.T) {
	f := newInstall(t)
	f.channel("experimental")
	dropped := errors.New("test disconnect")
	err := run(f.root, []string{"Update"}, func(url, path string, n int64) error {
		if strings.HasSuffix(url, ".zip") {
			f.write(path, "partial")
			return dropped
		}
		return f.fetch(url, path, n)
	})
	if err == nil {
		t.Fatal("interrupted transfer selected a version")
	}
	f.active("original")
	f.expectFile(f.file("original", "save/Hero"), "stable save")
	// The immediate retry must not encounter a stale lock or staging directory.
	f.action(true, "Update")
	f.active(masterID)
	f.action(true, "Rollback")
	f.write(f.file(masterID, "SLEX.exe"), "modified runtime")
	f.action(false, "Update")
	f.active("original")
	f.expectFile(f.file(masterID, "SLEX.exe"), "modified runtime")
}

func TestRetryFirstLaunch(t *testing.T) {
	for _, reason := range []string{"crash", "rollback"} {
		t.Run(reason, func(t *testing.T) {
			f := newInstall(t)
			f.channel("experimental")
			f.action(true, "Update")
			if reason == "crash" {
				f.action(true, "Recover", masterID)
			} else {
				f.action(true, "Rollback")
			}
			f.active("original")
			f.action(true, "Update")
			f.active(masterID)
			f.action(true, "Recover", masterID)
			f.active("original")
			f.action(true, "Update")
			// Simulate the launcher's acknowledgment after a clean exit.
			if err := os.Remove(filepath.Join(f.state, "PENDING")); err != nil {
				t.Fatal(err)
			}
			f.action(true, "Rollback")
			f.action(true, "Update")
			f.action(false, "Recover", masterID)
			f.active(masterID)
			if len(f.downloads) != 1 {
				t.Fatal("re-downloaded existing build")
			}
		})
	}
}
