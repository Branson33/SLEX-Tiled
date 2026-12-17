package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"regexp"
	"slices"
	"strings"
)

type Build struct {
	Revision    string `json:"revision"`
	Port        string `json:"port"`
	Subject     string `json:"subject"`
	SHA256      string `json:"sha256"`
	Track       string `json:"track"`
	UpstreamTag string `json:"upstream_tag"`
	Bytes       int64  `json:"bytes"`
	Missing     int64  `json:"missing"`
	Review      int64  `json:"review"`
}

type Catalog struct {
	Schema       int              `json:"schema"`
	Epoch        int64            `json:"epoch"`
	Stable       string           `json:"stable"`
	Experimental string           `json:"experimental"`
	Withdrawn    []string         `json:"withdrawn"`
	Promotions   []string         `json:"promotions"`
	Builds       map[string]Build `json:"builds"`
}

func channelFor(b Build) string {
	switch b.Track {
	case "official":
		return "stable"
	case "experimental":
		return "experimental"
	}
	return ""
}

var (
	sha40       = regexp.MustCompile("^[a-f0-9]{40}$")
	sha64       = regexp.MustCompile("^[a-f0-9]{64}$")
	officialTag = regexp.MustCompile("^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
)

// Counts must be present on a 1.3 entry. A missing review result isn't zero.
func (b *Build) UnmarshalJSON(data []byte) error {
	type wire Build
	var v struct {
		wire
		Missing *int64  `json:"missing"`
		Review  *int64  `json:"review"`
		Subject *string `json:"subject"`
	}
	if err := json.Unmarshal(data, &v); err != nil {
		return err
	}
	if v.Subject == nil {
		return errors.New("missing release description")
	}
	*b = Build(v.wire)
	b.Subject = *v.Subject
	if b.Track != "" {
		if v.Missing == nil || v.Review == nil || *v.Missing < 0 || *v.Review < 0 {
			return errors.New("invalid artwork report")
		}
		b.Missing = *v.Missing
		b.Review = *v.Review
	}
	return nil
}

func parseCatalog(s string) (Catalog, error) {
	var c Catalog
	if err := json.Unmarshal([]byte(s), &c); err != nil {
		return c, fmt.Errorf("invalid GitHub catalog: %w", err)
	}
	if c.Schema != 1 || c.Epoch < 1 || c.Withdrawn == nil || len(c.Withdrawn) > 10000 || c.Builds == nil {
		return c, errors.New("unsupported GitHub catalog")
	}
	for id, b := range c.Builds {
		if !validID(id) || !sha40.MatchString(b.Revision) || !sha40.MatchString(b.Port) || !sha64.MatchString(b.SHA256) || id[16:24] != b.Revision[:8] || b.Bytes < 1 || b.Bytes > 256<<20 {
			return c, errors.New("invalid release identity, size or checksum")
		}
		if b.Track != "" && (channelFor(b) == "" || b.Track == "official" && !officialTag.MatchString(b.UpstreamTag) || b.Track == "experimental" && b.UpstreamTag != "") {
			return c, errors.New("incorrect source channel")
		}
	}
	for _, list := range [][]string{c.Withdrawn, c.Promotions} {
		for _, key := range list {
			if _, ok := c.Builds[key]; !ok {
				return c, errors.New("unknown build in release history")
			}
		}
	}
	for channel, id := range map[string]string{"stable": c.Stable, "experimental": c.Experimental} {
		if id == "" {
			continue
		}
		b, ok := c.Builds[id]
		if !ok || slices.Contains(c.Withdrawn, id) {
			return c, errors.New("invalid or withdrawn channel selection")
		}
		if b.Track == "" {
			continue
		} // retained 1.2 history, never an install target
		if channelFor(b) != channel {
			return c, errors.New("wrong release channel")
		}
		if channel == "stable" && (!slices.Contains(c.Promotions, id) || b.Missing != 0 || b.Review != 0) {
			return c, errors.New("stable approval or artwork review incomplete")
		}
	}
	return c, nil
}

func compatible(prevText, newText string, c Catalog) error {
	if prevText == "" {
		return nil
	}
	prev, err := parseCatalog(prevText)
	if err != nil {
		return err
	}
	if c.Epoch < prev.Epoch || c.Epoch == prev.Epoch && strings.TrimSpace(prevText) != strings.TrimSpace(newText) {
		return errors.New("stale or conflicting release data, please retry later")
	}
	for id, b := range prev.Builds {
		if n, ok := c.Builds[id]; ok && n != b {
			return errors.New("existing release metadata changed")
		}
	}
	for _, id := range prev.Withdrawn {
		if !slices.Contains(c.Withdrawn, id) {
			return errors.New("withdrawal history changed")
		}
	}
	return nil
}
