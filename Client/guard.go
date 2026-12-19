package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strings"
)

// Windows puts saves next to SLEX.exe. The launcher also supports save/.
// .resume is the last save parked during play. The .0 lock and numbered
// level files may be all that remain after a crash. Never parse game data.
var sessionFile = regexp.MustCompile(`(?i)\+([0-9a-f]{4}|51)\+.+\.[0-9]+$`)
var protectedSave = errors.New("game in progress")
const delegated = "launcher-guard-v1"

func hasProgress(dir string) (bool, error) {
	entries, err := os.ReadDir(dir)
	if err != nil {
		return false, err
	}
	for _, entry := range entries {
		name := strings.ToLower(entry.Name())
		if strings.Contains(name, "-saved-game") || strings.HasSuffix(name, ".resume") ||
			strings.HasSuffix(name, ".sav") || sessionFile.MatchString(name) {
			return true, nil
		}
	}
	entries, err = os.ReadDir(filepath.Join(dir, "save"))
	if err != nil {
		return false, err
	}
	for _, entry := range entries {
		switch strings.ToLower(entry.Name()) {
		case ".gitkeep", "desktop.ini", "thumbs.db", ".ds_store":
			continue
		}
		return true, nil
	}
	return false, nil
}

func (s *install) guard(id, channel string) error {
	dir, err := gamePath(s.games, id)
	if err != nil {
		return err
	}
	active, err := readSmall(filepath.Join(dir, "Channel.txt"), 32)
	if err != nil || (active != "experimental" && active != "stable") {
		return errors.New("cannot verify the active game channel")
	}
	if active != "experimental" && channel != "experimental" {
		return nil
	}
	found, err := hasProgress(dir)
	if err != nil {
		return fmt.Errorf("cannot check for saves: %w", err)
	}
	if found {
		return protectedSave
	}
	return nil
}

// Pre-1.4.2 bootstraps run their own game update before launching the new
// window. Give them a persistent hold, distinct from the user's rollback.
// If the parent just selected a new build, inspect precisely its predecessor.
func (s *install) adopt(root string) error {
	if err := writeState(s.state, "HOLD", delegated); err != nil {
		return err
	}
	log, err := optional(filepath.Join(root, "Update.log"), "", maxState)
	if err != nil {
		return err
	}
	selected := "Selected " + s.current + ". Each build keeps its own saves."
	if !slices.Contains(strings.Split(strings.ReplaceAll(log, "\r\n", "\n"), "\n"), selected) {
		return nil
	}
	h, err := ids(s.state, "HISTORY")
	if err != nil || len(h) == 0 || slices.Contains(s.blocked, h[0]) {
		return err
	}
	current, err := gamePath(s.games, s.current)
	if err != nil {
		return err
	}
	channel, err := readSmall(filepath.Join(current, "Channel.txt"), 32)
	if err != nil {
		return err
	}
	if err = s.guard(h[0], channel); err != protectedSave {
		return err
	}
	if err = testInstalled(s.games, h[0], nil); err != nil {
		return err
	}
	if err = s.switchTo(h[0], false); err != nil {
		return err
	}
	fmt.Println("Kept the previous installation with your character.")
	return protectedSave
}

func (s *install) startupGame(root string, child bool) error {
	hold, err := optional(filepath.Join(s.state, "HOLD"), "", 64)
	if err != nil {
		return err
	}
	if hold != "" && hold != delegated {
		fmt.Println("Rollback retained. Press Update to resume automatic game updates.")
		return nil
	}
	if child && hold == "" {
		if err = s.adopt(root); err != nil {
			return err
		}
	}
	return s.update(true)
}
