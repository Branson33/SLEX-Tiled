// Update.exe is the pinned, console-free child of the SLEX desktop launcher.
// Startup also checks for a verified, side-by-side launcher pair.
package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"time"
	"unicode"
)

var repository = "Branson33/SLEX-Tiled"

type install struct {
	games, state string
	current      string
	blocked      []string
	fetch        func(string, string, int64) error
}

func (s *install) switchTo(id string, fresh bool) error {
	if !selection(id) || slices.Contains(s.blocked, id) {
		return errors.New("cannot activate an invalid or withdrawn version")
	}
	history, err := ids(s.state, "HISTORY")
	if err != nil {
		return err
	}
	// PENDING belongs to the active build. The launcher clears it on a
	// clean exit. Remember unfinished trials across channel changes and
	// recovery, including a PENDING left by the previous launcher.
	trials, err := ids(s.state, "UNTRIED")
	if err != nil {
		return err
	}
	pending, err := optional(filepath.Join(s.state, "PENDING"), "", 64)
	if err != nil {
		return err
	}
	if pending == "" {
		trials = slices.DeleteFunc(trials, func(k string) bool { return k == s.current })
	} else if validID(pending) && !slices.Contains(trials, pending) {
		trials = append(trials, pending)
	}
	if fresh && !slices.Contains(trials, id) {
		trials = append(trials, id)
	}
	if err = writeState(s.state, "UNTRIED", strings.Join(trials, "\n")); err != nil {
		return err
	}
	var next []string
	for _, key := range append([]string{s.current}, history...) {
		if key != id && !slices.Contains(s.blocked, key) && !slices.Contains(next, key) {
			next = append(next, key)
		}
	}
	if err = writeState(s.state, "HISTORY", strings.Join(next, "\n")); err != nil {
		return err
	}
	if slices.Contains(trials, id) {
		if err = writeState(s.state, "PENDING", id); err != nil {
			return err
		}
	} else {
		file := filepath.Join(s.state, "PENDING")
		if err = regularFile(file); err == nil {
			err = os.Remove(file)
		}
		if err != nil && !errors.Is(err, os.ErrNotExist) {
			return err
		}
	}
	if err = writeState(s.state, "CURRENT", id); err != nil {
		return err
	}
	fmt.Printf("Selected %s. Each build keeps its own saves.\n", id)
	return nil
}

func (s *install) restore() error {
	history, err := ids(s.state, "HISTORY")
	if err != nil {
		return err
	}
	for _, key := range append(history, "original") {
		if key == s.current || slices.Contains(s.blocked, key) {
			continue
		}
		if testInstalled(s.games, key, nil) != nil {
			fmt.Printf("Skipping unavailable or damaged build %s.\n", key)
			continue
		}
		return s.switchTo(key, false)
	}
	return errors.New("no earlier usable build is available")
}

func (s *install) update(protect bool) error {
	original, err := gamePath(s.games, "original")
	if err != nil {
		return err
	}
	baseID, err := readSmall(filepath.Join(original, "BuildId.txt"), 64)
	if err != nil || !validID(baseID) {
		return errors.New("invalid original game. Extract the full Windows ZIP")
	}
	channel, err := readSmall(filepath.Join(s.state, "CHANNEL"), 32)
	if errors.Is(err, os.ErrNotExist) {
		channel, err = optional(filepath.Join(original, "Channel.txt"), "stable", 32)
	}
	if err != nil || channel != "stable" && channel != "experimental" {
		return errors.New("invalid update channel. Choose a channel in the launcher")
	}
	fmt.Printf("Checking %s releases for %s ...\n", channel, repository)
	stage, err := os.MkdirTemp(s.games, ".stage-")
	if err != nil {
		return err
	}
	defer os.RemoveAll(stage)
	manifest := filepath.Join(stage, "channels.json")
	if err = s.fetch("https://raw.githubusercontent.com/"+repository+"/channels/channels.json", manifest, maxState); err != nil {
		return err
	}
	text, err := readSmall(manifest, maxState)
	if err != nil {
		return err
	}
	catalog, err := parseCatalog(text)
	if err != nil {
		return err
	}
	old, err := optional(filepath.Join(s.state, "channels.json"), "", maxState)
	if err != nil {
		return err
	}
	if err = compatible(old, text, catalog); err != nil {
		return err
	}
	blocked := slices.Clone(catalog.Withdrawn)
	if slices.Contains(blocked, baseID) {
		blocked = append(blocked, "original")
	}
	for _, key := range s.blocked {
		if !slices.Contains(blocked, key) {
			return errors.New("stale withdrawal history")
		}
	}
	if err = writeState(s.state, "WITHDRAWN", strings.Join(blocked, "\n")); err != nil {
		return err
	}
	if err = writeState(s.state, "channels.json", text); err != nil {
		return err
	}
	s.blocked = blocked
	if slices.Contains(blocked, s.current) {
		fmt.Println("This version has been withdrawn. Checking earlier installations.")
		if s.restore() == nil {
			return nil
		}
		fmt.Println("Checking for a replacement.")
	}
	target := catalog.Stable
	if channel == "experimental" {
		target = catalog.Experimental
	}
	if target == "" {
		return fmt.Errorf("no approved %s release yet", channel)
	}
	build := catalog.Builds[target]
	if channelFor(build) != channel {
		return errors.New("this older package cannot replace a 1.3 game")
	}
	if channel == "stable" {
		fmt.Println("Approved official release " + build.UpstreamTag)
	}
	if build.Missing+build.Review != 0 {
		fmt.Printf("Pending reviews: %d. Missing artwork: %d.\n", build.Review, build.Missing)
	}
	desc := strings.Map(func(r rune) rune {
		if unicode.IsControl(r) || unicode.In(r, unicode.Cf) {
			return ' '
		}
		return r
	}, build.Subject)
	fmt.Printf("Upstream %.12s  %.200s\n", build.Revision, desc)
	if target == baseID {
		target = "original"
	}
	if target == s.current {
		if err = testInstalled(s.games, target, &build); err != nil {
			return err
		}
		fmt.Printf("Already up to date on %s.\n", channel)
		return nil
	}
	if protect {
		if err = s.guard(s.current,channel);err!=nil{return err}
	}
	dest := filepath.Join(s.games, target)
	if err = folder(dest); err == nil {
		if err = testInstalled(s.games, target, &build); err != nil {
			return err
		}
		if protect {
			if err = s.guard(s.current, channel); err != nil {
				return err
			}
		}
		return s.switchTo(target, false)
	} else if !errors.Is(err, os.ErrNotExist) || !validID(target) {
		return err
	}

	fmt.Printf("Downloading %d MiB ...\n", (build.Bytes+(1<<20)-1)>>20)
	archive := filepath.Join(stage, "game.zip")
	if err = s.fetch("https://github.com/"+repository+"/releases/download/tiled-"+target+"/SLEX-Game.zip", archive, build.Bytes); err != nil {
		return err
	}
	fmt.Println("Checking SHA-256, game files and save folder ...")
	payload := filepath.Join(stage, "payload")
	if err = expandGame(archive, payload, target, build); err != nil {
		return err
	}
	// Stage and target live under the same validated Games directory.
	if err = os.Rename(payload, dest); err != nil {
		return err
	}
	if err = testInstalled(s.games, target, &build); err != nil {
		return err
	}
	if protect {
		if err = s.guard(s.current, channel); err != nil {
			return err
		}
	}
	return s.switchTo(target, true)
}

func run(root string, args []string, fetch func(string, string, int64) error) error {
	if len(args) == 0 || !(len(args) == 1 && (args[0] == "Startup" || args[0] == "Child" || args[0] == "Request" || args[0] == "Update" || args[0] == "Rollback") ||
		len(args) == 2 && args[0] == "Recover" && validID(args[1])) {
		return errors.New("open SLEX Tiled.exe and choose Update or Rollback")
	}
	s := install{games: filepath.Join(root, "Games"), state: filepath.Join(root, "Releases"), fetch: fetch}
	if err := folder(root); err != nil {
		return err
	}
	if err := folder(s.games); err != nil {
		return fmt.Errorf("extract the entire game into a writable folder: %w", err)
	}
	if err := os.Mkdir(s.state, 0700); err != nil && !errors.Is(err, os.ErrExist) {
		return err
	}
	if err := folder(s.state); err != nil {
		return err
	}
	path := filepath.Join(s.state, "update.lock")
	if err := regularFile(path); err != nil && !errors.Is(err, os.ErrNotExist) {
		return err
	}
	lock, err := lockFile(path)
	// The old launcher starts its successor just before releasing the lock.
	for i := 0; args[0] == "Child" && err != nil && i < 60; i++ {
		time.Sleep(50 * time.Millisecond)
		lock, err = lockFile(path)
	}
	if err != nil {
		return fmt.Errorf("another update may be active or the folder may be read-only: %w", err)
	}
	defer lock.Close()
	s.current, err = optional(filepath.Join(s.state, "CURRENT"), "original", 64)
	if err != nil || !selection(s.current) {
		return errors.New("invalid CURRENT game selection")
	}
	s.blocked, err = ids(s.state, "WITHDRAWN")
	if err != nil {
		return err
	}
	switch args[0] {
	case "Rollback":
		if err := s.restore(); err != nil {
			return err
		}
		return writeState(s.state, "HOLD", "rollback")
	case "Recover":
		pending, e := readSmall(filepath.Join(s.state, "PENDING"), 64)
		if e != nil || pending != args[1] || pending != s.current {
			return errors.New("no matching failed first launch")
		}
		s.blocked = append(s.blocked, s.current)
		if err := s.restore(); err != nil {
			return err
		}
		return writeState(s.state, "HOLD", "rollback")
	case "Startup", "Child":
		if os.Getenv("SLEX_OFFLINE") == "1" {
			fmt.Println("Offline mode. Startup checks skipped.")
			return nil
		}
		if args[0] == "Startup" {
			if next := startupHub(root); next != "" && launchHub(root, next) {
				return handedOff
			}
		}
		return s.startupGame(root, args[0] == "Child")
	default:
		if err := s.update(args[0] == "Request"); err != nil {
			return err
		}
		if exe, e := os.Executable(); e == nil && strings.HasPrefix(filepath.Base(filepath.Dir(filepath.Dir(exe))), "Hub-") {
			return writeState(s.state, "HOLD", delegated)
		}
		if hold, e := optional(filepath.Join(s.state, "HOLD"), "", 64); e == nil && hold == delegated {
			return nil
		}
		if err := os.Remove(filepath.Join(s.state, "HOLD")); err != nil && !errors.Is(err, os.ErrNotExist) {
			return err
		}
		return nil
	}
}

var handedOff = errors.New("new launcher started")

func main() {
	exe, err := os.Executable()
	if err == nil {
		root := filepath.Dir(filepath.Dir(exe))
		if strings.HasPrefix(filepath.Base(root), "Hub-") && filepath.Base(filepath.Dir(root)) == "Client" {
			root = filepath.Dir(filepath.Dir(root))
		}
		err = run(root, os.Args[1:], download)
		if err == protectedSave {
			fmt.Println("Game in progress. Press Play to continue this build. Update can switch builds after confirmation. Saves stay with their original build.")
			os.Exit(43)
		}
		if err == handedOff {
			os.Exit(42)
		}
	}
	if err != nil {
		fmt.Println("Update stopped.", err)
		os.Exit(1)
	}
}
