package main

import (
	"archive/zip"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"time"
)

// Keep the on-disk format compatible with 1.2 and 1.3. Save files, scores
// and player settings deliberately do not participate in these checks.
var runtimeNames = []string{"SLEX Tiled.exe", "SLEX.exe", "nhdefkey.dll", "nh340key.dll", "nhraykey.dll", "nhshare", "BuildId.txt", "Revision.txt"}

type gameReceipt struct {
	SHA256 string            `json:"sha256"`
	Hashes map[string]string `json:"hashes"`
}

const gameFileMax = 192 << 20

var (
	gameMemberName = regexp.MustCompile(`^SLEX/[A-Za-z0-9][A-Za-z0-9 ._-]{0,127}$`)
	deviceName     = regexp.MustCompile(`(?i)^(con|aux|nul|prn|com[0-9]|lpt[0-9]) *(\.|$)`)
)

func archiveDigest(f *os.File, minSize, maxSize int64) (string, error) {
	st, err := f.Stat()
	if err != nil {
		return "", err
	}
	if !st.Mode().IsRegular() || st.Size() < minSize || st.Size() > maxSize {
		return "", errors.New("invalid file size or type")
	}
	h := sha256.New()
	n, err := io.Copy(h, io.LimitReader(f, st.Size()+1))
	if err != nil {
		return "", err
	}
	if n != st.Size() {
		return "", errors.New("file changed during verification")
	}
	return hex.EncodeToString(h.Sum(nil)), nil
}

func runtimeHash(path string) (string, error) {
	if err := regularFile(path); err != nil {
		return "", err
	}
	f, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer f.Close()
	return archiveDigest(f, 1, gameFileMax)
}

func checkGameIdentity(game, id string, b *Build) error {
	actual, err := readSmall(filepath.Join(game, "BuildId.txt"), 64)
	if err != nil {
		return err
	}
	if !validID(actual) || (id != "original" && id != actual) {
		return errors.New("unexpected game build ID")
	}
	revision, err := readSmall(filepath.Join(game, "Revision.txt"), 64)
	if err != nil {
		return err
	}
	if !sha40.MatchString(revision) || (b != nil && b.Revision != revision) {
		return errors.New("unexpected game revision")
	}
	if b != nil {
		channel, err := readSmall(filepath.Join(game, "Channel.txt"), 32)
		if err != nil {
			return err
		}
		if (channel != "stable" && channel != "experimental") || channel != channelFor(*b) {
			return errors.New("unexpected package channel")
		}
	}
	return nil
}

func testInstalled(games, id string, b *Build) error {
	game, err := gamePath(games, id)
	if err != nil {
		return err
	}
	if err := checkGameIdentity(game, id, b); err != nil {
		return err
	}
	if id == "original" {
		// A full, manually extracted release has no installation receipt.
		for _, name := range runtimeNames {
			path := filepath.Join(game, name)
			if err := regularFile(path); err != nil {
				return err
			}
			st, err := os.Stat(path)
			if err != nil {
				return err
			}
			if st.Size() <= 0 || st.Size() > gameFileMax {
				return fmt.Errorf("invalid original %s", name)
			}
		}
		return nil
	}
	raw, err := readSmall(filepath.Join(games, id, "receipt.json"), maxState)
	if err != nil {
		return err
	}
	var receipt gameReceipt
	if err := json.Unmarshal([]byte(raw), &receipt); err != nil || !sha64.MatchString(receipt.SHA256) {
		return errors.New("invalid game receipt")
	}
	if b != nil && receipt.SHA256 != b.SHA256 {
		return errors.New("installed release checksum changed")
	}
	names := runtimeNames
	// Channel.txt was introduced in 1.3. Only the older layout lacks both
	// the channel file and its receipt entry.
	_, hasHash := receipt.Hashes["Channel.txt"]
	if _, err := os.Lstat(filepath.Join(game, "Channel.txt")); hasHash || b != nil || !errors.Is(err, os.ErrNotExist) {
		names = append(names, "Channel.txt")
	}
	for _, name := range names {
		digest, err := runtimeHash(filepath.Join(game, name))
		if err != nil {
			return err
		}
		if digest != receipt.Hashes[name] {
			return fmt.Errorf("changed runtime file %s. Back up your saves before repair", name)
		}
	}
	return nil
}

// Check all entries, including Windows name aliases, before writing any files.
// Only the two known directory markers and flat SLEX files are allowed.
func checkGameEntries(entries []*zip.File) error {
	if len(entries) > 256 {
		return errors.New("too many entries in game archive")
	}
	seen := make(map[string]bool)
	var total uint64
	for _, entry := range entries {
		key := strings.ToLower(strings.TrimSuffix(entry.Name, "/"))
		mode := (entry.ExternalAttrs >> 16) & 0xf000
		if seen[key] || (mode != 0 && mode != 0x4000 && mode != 0x8000) || entry.ExternalAttrs&0x400 != 0 {
			return errors.New("duplicate or linked archive entry")
		}
		seen[key] = true
		if entry.Name == "SLEX/" || entry.Name == "SLEX/save/" {
			if entry.UncompressedSize64 != 0 || mode == 0x8000 {
				return errors.New("invalid game folder entry")
			}
			continue
		}
		if !entry.Mode().IsRegular() || mode == 0x4000 || entry.ExternalAttrs&0x10 != 0 || !gameMemberName.MatchString(entry.Name) {
			return errors.New("unsafe archive path or file type")
		}
		name := strings.TrimPrefix(entry.Name, "SLEX/")
		if deviceName.MatchString(name) || strings.EqualFold(name, "save") || strings.TrimRight(name, " .") != name {
			return errors.New("invalid Windows filename")
		}
		if entry.UncompressedSize64 > gameFileMax {
			return errors.New("oversized game file")
		}
		total += entry.UncompressedSize64
		if total > 768<<20 {
			return errors.New("game archive exceeds size limit")
		}
	}
	if !seen["slex/save"] {
		return errors.New("game archive lacks its save directory")
	}
	return nil
}

func extractGameFile(game string, entry *zip.File) error {
	src, err := entry.Open()
	if err != nil {
		return err
	}
	defer src.Close()
	dest, err := os.OpenFile(filepath.Join(game, strings.TrimPrefix(entry.Name, "SLEX/")), os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if err != nil {
		return err
	}
	size := int64(entry.UncompressedSize64)
	n, err := io.Copy(dest, io.LimitReader(src, size+1))
	closeErr := dest.Close()
	if err != nil {
		return err
	}
	if n != size {
		return errors.New("truncated game file")
	}
	return closeErr
}

// Only a verified archive may create a new private payload. The caller
// renames this directory into Games after all files and the receipt pass.
func expandGame(archivePath, dest, id string, b Build) error {
	if !validID(id) || b.Bytes <= 0 || b.Bytes > 256<<20 {
		return errors.New("invalid package identity or size")
	}
	if err := folder(filepath.Dir(dest)); err != nil {
		return err
	}
	if err := regularFile(archivePath); err != nil {
		return err
	}
	f, err := os.Open(archivePath)
	if err != nil {
		return err
	}
	defer f.Close()
	digest, err := archiveDigest(f, b.Bytes, b.Bytes)
	if err != nil || digest != b.SHA256 {
		return errors.New("download checksum or size mismatch")
	}
	// Use the same open file for hashing and parsing.
	z, err := zip.NewReader(f, b.Bytes)
	if err != nil {
		return err
	}
	if err := checkGameEntries(z.File); err != nil {
		return err
	}
	if err := os.Mkdir(dest, 0700); err != nil {
		return err
	}
	complete := false
	defer func() {
		if !complete {
			os.RemoveAll(dest)
		}
	}()
	game := filepath.Join(dest, "SLEX")
	if err := os.Mkdir(game, 0700); err != nil {
		return err
	}
	if err := os.Mkdir(filepath.Join(game, "save"), 0700); err != nil {
		return err
	}
	deadline := time.Now().Add(15 * time.Minute)
	for _, entry := range z.File {
		if strings.HasSuffix(entry.Name, "/") {
			continue
		}
		if time.Now().After(deadline) {
			return errors.New("game extraction timed out")
		}
		if err := extractGameFile(game, entry); err != nil {
			return err
		}
	}
	if err := checkGameIdentity(game, id, &b); err != nil {
		return err
	}
	receipt := gameReceipt{SHA256: digest, Hashes: make(map[string]string)}
	for _, name := range append(runtimeNames, "Channel.txt") {
		h, err := runtimeHash(filepath.Join(game, name))
		if err != nil {
			return fmt.Errorf("missing or invalid %s: %w", name, err)
		}
		receipt.Hashes[name] = h
	}
	dst, err := os.OpenFile(filepath.Join(dest, "receipt.json"), os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if err != nil {
		return err
	}
	err = json.NewEncoder(dst).Encode(receipt)
	closeErr := dst.Close()
	if err != nil {
		return err
	}
	if closeErr != nil {
		return closeErr
	}
	complete = true
	return nil
}
