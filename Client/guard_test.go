package main

import (
	"os"
	"path/filepath"
	"testing"
)

func experimentalRun(t *testing.T) *installFixture {
	t.Helper()
	t.Setenv("SLEX_OFFLINE", "0")
	f := newInstall(t)
	f.channel("experimental")
	f.action(true, "Update")
	f.add(nextID, "experimental", "experimental")
	f.manifest.Experimental = nextID
	f.manifest.Epoch++
	return f
}

func TestPauseUntilFinished(t *testing.T) {
	for _, name := range []string{"save/Hero", "user+9579+Hero.SLEX9579-saved-game", "hero.resume", "Hero.SAV", "user+9579+Hero.0", "user+9579+Hero.17"} {
		t.Run(name, func(t *testing.T) {
			f := experimentalRun(t)
			save := f.file(masterID, name)
			f.write(save, "character")
			for _, mode := range []string{"Child", "Request"} {
				if err := run(f.root, []string{mode}, f.fetch); err != protectedSave {
					t.Fatalf("%s returned %v", mode, err)
				}
				f.active(masterID)
				f.expectFile(save, "character")
			}
			if len(f.downloads) != 1 {
				t.Fatal("downloaded a game while paused")
			}
			if err := os.Remove(save); err != nil {
				t.Fatal(err)
			}
			f.action(true, "Child")
			f.active(nextID)
			f.expectFile(f.file("original", "save/Hero"), "stable save")
		})
	}
}

func TestFirstHandoff(t *testing.T) {
	f := experimentalRun(t)
	f.write(f.file(masterID, "save/Hero"), "unfinished")
	f.action(true, "Update")
	f.write(filepath.Join(f.root, "Update.log"), "Selected "+nextID+". Each build keeps its own saves.\r\n")
	for range 2 {
		if err := run(f.root, []string{"Child"}, f.fetch); err != protectedSave {
			t.Fatal(err)
		}
		f.active(masterID)
	}
	f.action(true, "Update")
	f.active(nextID)
	f.action(true, "Rollback")
	f.action(true, "Child")
	f.active(masterID)
	f.expectFile(f.file(masterID, "save/Hero"), "unfinished")
}

func TestSaveDuringDownload(t *testing.T) {
	f := experimentalRun(t)
	err := run(f.root, []string{"Child"}, func(url, dst string, size int64) error {
		err := f.fetch(url, dst, size)
		if len(f.downloads) == 2 {
			f.write(f.file(masterID, "save/Hero"), "saved during update")
		}
		return err
	})
	if err != protectedSave {
		t.Fatal(err)
	}
	f.active(masterID)
}

func stableUpgrade(t *testing.T) *installFixture {
	t.Helper()
	t.Setenv("SLEX_OFFLINE", "0")
	f := newInstall(t)
	f.add(nextID, "official", "stable")
	f.manifest.Stable = nextID
	f.manifest.Promotions = append(f.manifest.Promotions, nextID)
	return f
}

func TestStablePauseAndResume(t *testing.T) {
	for _, name := range []string{"save/Hero", "user-Hero.SLEX9579-saved-game", "hero.resume", "user+9579+Hero.0"} {
		t.Run(name, func(t *testing.T) {
			f := stableUpgrade(t)
			save := f.file("original", name)
			if err := os.Rename(f.file("original", "save/Hero"), save); err != nil && name != "save/Hero" {
				t.Fatal(err)
			}
			for _, mode := range []string{"Child", "Request"} {
				if err := run(f.root, []string{mode}, f.fetch); err != protectedSave {
					t.Fatalf("%s returned %v", mode, err)
				}
				f.active("original")
				f.expectFile(save, "stable save")
			}
			if len(f.downloads) != 0 {
				t.Fatal("downloaded a Stable game while paused")
			}
			if err := os.Remove(save); err != nil {
				t.Fatal(err)
			}
			f.action(true, "Child")
			f.active(nextID)
		})
	}
}

func TestStableLegacyHandoff(t *testing.T) {
	f := stableUpgrade(t)
	f.action(true, "Update")
	f.write(filepath.Join(f.root, "Update.log"), "Selected "+nextID+". Each build keeps its own saves.\r\n")
	if err := run(f.root, []string{"Child"}, f.fetch); err != protectedSave {
		t.Fatal(err)
	}
	f.active("original")
	f.action(true, "Update")
	f.active(nextID)
	f.expectFile(f.file("original", "save/Hero"), "stable save")
}
