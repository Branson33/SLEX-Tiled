package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

const archiveID = "20261217-183536-ac175d59-b4546c"
const archiveRev = "ac175d597fc37e8012b42802e41d6795c841ca8d"

func archiveFixture(t *testing.T, omit string, additional ...string) (string, Build) {
	t.Helper()
	var buf bytes.Buffer
	z := zip.NewWriter(&buf)
	add := func(name, text string) {
		t.Helper()
		w, err := z.Create(name)
		if err != nil {
			t.Fatal(err)
		}
		if _, err = w.Write([]byte(text)); err != nil {
			t.Fatal(err)
		}
	}
	if omit != "save/" {
		add("SLEX/save/", "")
	}
	for _, name := range append(runtimeNames, "Channel.txt", "defaults.nh") {
		if name == omit {
			continue
		}
		text := "content"
		switch name {
		case "BuildId.txt":
			text = archiveID + "\r\n"
		case "Revision.txt":
			text = archiveRev + "\n"
		case "Channel.txt":
			text = "experimental\n"
		}
		add("SLEX/"+name, text)
	}
	for _, name := range additional {
		add(name, "extra")
	}
	if err := z.Close(); err != nil {
		t.Fatal(err)
	}
	p := filepath.Join(t.TempDir(), "archive.zip")
	if err := os.WriteFile(p, buf.Bytes(), 0600); err != nil {
		t.Fatal(err)
	}
	sum := sha256.Sum256(buf.Bytes())
	return p, Build{SHA256: hex.EncodeToString(sum[:]), Bytes: int64(buf.Len()), Revision: archiveRev, Track: "experimental"}
}

func TestArchiveReceiptAndIsolation(t *testing.T) {
	archive, b := archiveFixture(t, "")
	games := t.TempDir()
	dest := filepath.Join(games, archiveID)
	if err := expandGame(archive, dest, archiveID, b); err != nil {
		t.Fatal(err)
	}
	game := filepath.Join(dest, "SLEX")
	for _, name := range []string{"save/Betsy", "defaults.nh", "record"} {
		if err := os.WriteFile(filepath.Join(game, name), []byte("user"), 0600); err != nil {
			t.Fatal(err)
		}
	}
	if err := expandGame(archive, dest, archiveID, b); err == nil {
		t.Fatal("existing installation overwritten")
	}
	if data, err := os.ReadFile(filepath.Join(game, "save", "Betsy")); err != nil || string(data) != "user" {
		t.Fatal("save damaged")
	}
	if err := testInstalled(games, archiveID, &b); err != nil {
		t.Fatal(err)
	}
	changed := b
	changed.SHA256 = strings.Repeat("1", 64)
	if err := testInstalled(games, archiveID, &changed); err == nil {
		t.Fatal("changed release hash")
	}
	if err := os.WriteFile(filepath.Join(game, "Channel.txt"), []byte("stable"), 0600); err != nil {
		t.Fatal(err)
	}
	if err := testInstalled(games, archiveID, nil); err == nil {
		t.Fatal("wrong channel file")
	}
	receiptPath := filepath.Join(dest, "receipt.json")
	var receipt gameReceipt
	raw, err := os.ReadFile(receiptPath)
	if err != nil || json.Unmarshal(raw, &receipt) != nil || receipt.SHA256 != b.SHA256 || len(receipt.Hashes) != len(runtimeNames)+1 {
		t.Fatal("missing receipt entries")
	}
	delete(receipt.Hashes, "Channel.txt")
	raw, err = json.MarshalIndent(receipt, "", "  ")
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(receiptPath, raw, 0600); err != nil {
		t.Fatal(err)
	}
	if err := testInstalled(games, archiveID, nil); err == nil {
		t.Fatal("unrecorded channel")
	}
	if err := os.Remove(filepath.Join(game, "Channel.txt")); err != nil {
		t.Fatal(err)
	}
	if err := testInstalled(games, archiveID, nil); err != nil {
		t.Fatal("legacy rollback", err)
	}
	if err := testInstalled(games, archiveID, &b); err == nil {
		t.Fatal("legacy package reactivated through modern catalog")
	}
	if err := os.WriteFile(filepath.Join(game, "SLEX.exe"), []byte("modified"), 0600); err != nil {
		t.Fatal(err)
	}
	if err := testInstalled(games, archiveID, nil); err == nil {
		t.Fatal("modified binary accepted")
	}
}

func TestArchiveRejectUnsafe(t *testing.T) {
	bad := func(p, id string, b Build) {
		t.Helper()
		dest := filepath.Join(t.TempDir(), "payload")
		if err := expandGame(p, dest, id, b); err == nil {
			t.Fatal("invalid archive accepted")
		}
		if _, err := os.Lstat(dest); !os.IsNotExist(err) {
			t.Fatal("failed payload left behind")
		}
	}
	for _, name := range []string{"SLEX/../escape", "/SLEX/file", "SLEX/child/data", "SLEX/file.", "SLEX/AUX.txt", "SLEX/com1 .txt", "SLEX/PRN", "SLEX/Nul", "SLEX/save/player", "SLEX/save", "SLEX/file:alt", "SLEX/foo ", "SLEX/Slex.EXE", "SLEX/NUL.COM", "SLEX/a\\b", "Client/Update.exe"} {
		p, b := archiveFixture(t, "", name)
		bad(p, archiveID, b)
	}
	for _, name := range []string{"save/", "Channel.txt", "Revision.txt", "BuildId.txt", "SLEX.exe", "nhdefkey.dll"} {
		p, b := archiveFixture(t, name)
		bad(p, archiveID, b)
	}
	p, b := archiveFixture(t, "")
	bad(p, "20261218-141516-ac175d59-123456", b)
	bad(p, "../invalid", b)
	changed := b
	changed.Track = "official"
	bad(p, archiveID, changed)
	changed = b
	changed.Revision = strings.Repeat("a", 40)
	bad(p, archiveID, changed)
	changed = b
	changed.SHA256 = strings.Repeat("f", 64)
	bad(p, archiveID, changed)
	changed = b
	changed.Bytes--
	bad(p, archiveID, changed)
}

func TestArchiveSizesAndAttributes(t *testing.T) {
	member := func(name string, size uint64, attrs uint32) *zip.File {
		return &zip.File{FileHeader: zip.FileHeader{Name: name, UncompressedSize64: size, ExternalAttrs: attrs}}
	}
	save := member("SLEX/save/", 0, 0)
	for _, attrs := range []uint32{0xa000 << 16, 0x400, 0x10, 0x4000 << 16, 0x6000 << 16} {
		if checkGameEntries([]*zip.File{save, member("SLEX/f", 20, attrs)}) == nil {
			t.Fatal("linked or non-regular archive entry accepted")
		}
	}
	if checkGameEntries([]*zip.File{save, member("SLEX/f", gameFileMax+1, 0)}) == nil {
		t.Fatal("oversized member accepted")
	}
	entries := []*zip.File{save}
	for _, n := range []string{"a", "b", "c", "d"} {
		entries = append(entries, member("SLEX/"+n, gameFileMax, 0))
	}
	if err := checkGameEntries(entries); err != nil {
		t.Fatal(err)
	}
	if checkGameEntries(append(entries, member("SLEX/f", 1, 0))) == nil {
		t.Fatal("oversized archive accepted")
	}
	if checkGameEntries(make([]*zip.File, 257)) == nil {
		t.Fatal("too many members accepted")
	}
}

func TestArchiveRefusesLinks(t *testing.T) {
	archive, b := archiveFixture(t, "")
	root := t.TempDir()
	linked := filepath.Join(root, "link")
	if err := os.Symlink(root, linked); err != nil {
		t.Skip("symlinks unavailable", err)
	}
	if err := expandGame(archive, filepath.Join(linked, archiveID), archiveID, b); err == nil {
		t.Fatal("accepted linked staging folder")
	}
	if err := expandGame(archive, filepath.Join(root, archiveID), archiveID, b); err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(root, archiveID, "SLEX", "nhshare")
	if err := os.Rename(path, path+".copy"); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(path+".copy", path); err != nil {
		t.Fatal(err)
	}
	if err := testInstalled(root, archiveID, &b); err == nil {
		t.Fatal("accepted runtime link with matching digest")
	}
}
