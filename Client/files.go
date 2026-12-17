package main

import (
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"unicode/utf8"
)

const maxState = 1 << 20

var idPattern = regexp.MustCompile("^[0-9]{8}-[0-9]{6}-[0-9a-f]{8}-[0-9a-f]{6}$")

func validID(id string) bool   { return idPattern.MatchString(id) }
func selection(id string) bool { return id == "original" || validID(id) }

func checkEntry(path string, dir bool) error {
	fi, err := os.Lstat(path)
	if err != nil {
		return err
	}
	if isReparse(fi) || fi.IsDir() != dir || (!dir && !fi.Mode().IsRegular()) {
		return fmt.Errorf("unexpected link or file type at %s", path)
	}
	return nil
}
func regularFile(path string) error { return checkEntry(path, false) }
func folder(path string) error      { return checkEntry(path, true) }

func gamePath(games, id string) (string, error) {
	if !selection(id) {
		return "", errors.New("invalid game ID")
	}
	base := filepath.Join(games, id)
	game := filepath.Join(base, "SLEX")
	for _, path := range []string{games, base, game, filepath.Join(game, "save")} {
		if err := folder(path); err != nil {
			return "", err
		}
	}
	return game, nil
}

func readSmall(path string, max int64) (string, error) {
	if err := regularFile(path); err != nil {
		return "", err
	}
	f, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer f.Close()
	b, err := io.ReadAll(io.LimitReader(f, max+1))
	if err != nil {
		return "", err
	}
	if int64(len(b)) > max || !utf8.Valid(b) {
		return "", fmt.Errorf("invalid or oversized file %s", path)
	}
	return strings.TrimRight(strings.TrimPrefix(string(b), "\ufeff"), "\r\n"), nil
}
func optional(path, fallback string, limit int64) (string, error) {
	s, err := readSmall(path, limit)
	if errors.Is(err, os.ErrNotExist) {
		return fallback, nil
	}
	return s, err
}

// Complete one short file before replacing it. CURRENT is switched last.
func writeState(dir, name, value string) error {
	if len(value) >= maxState {
		return errors.New("state file too large")
	}
	dest := filepath.Join(dir, name)
	if err := regularFile(dest); err != nil && !errors.Is(err, os.ErrNotExist) {
		return err
	}
	f, err := os.CreateTemp(dir, ".state-*")
	if err != nil {
		return err
	}
	defer os.Remove(f.Name())
	if _, err = f.WriteString(value + "\n"); err == nil {
		err = f.Sync()
	}
	if e := f.Close(); err == nil {
		err = e
	}
	if err != nil {
		return err
	}
	return os.Rename(f.Name(), dest)
}
func ids(dir, name string) ([]string, error) {
	s, err := optional(filepath.Join(dir, name), "", maxState)
	if err != nil || s == "" {
		return nil, err
	}
	list := strings.Split(strings.ReplaceAll(s, "\r\n", "\n"), "\n")
	for _, id := range list {
		if !selection(id) {
			return nil, fmt.Errorf("bad release ID in %s", name)
		}
	}
	return list, nil
}
