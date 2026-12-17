package main

import (
	"context"
	"crypto/tls"
	"errors"
	"fmt"
	"io"
	"net"
	"net/http"
	"net/url"
	"os"
	"time"
)

var (
	errDownloadHost  = errors.New("Unexpected download address. Only approved GitHub HTTPS hosts are allowed.")
	errRedirectCount = errors.New("Too many redirects while downloading the update.")
)

func allowedDownload(u *url.URL) bool {
	if u.Scheme != "https" || u.User != nil || u.Opaque != "" || u.Fragment != "" {
		return false
	}
	switch u.Hostname() {
	case "github.com", "raw.githubusercontent.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com":
		return u.Host == u.Hostname() || u.Host == u.Hostname()+":443"
	}
	return false
}

func download(address, destination string, limit int64) error {
	tr := &http.Transport{
		Proxy:                 http.ProxyFromEnvironment,
		DialContext:           (&net.Dialer{Timeout: 15 * time.Second}).DialContext,
		TLSClientConfig:       &tls.Config{MinVersion: tls.VersionTLS12},
		TLSHandshakeTimeout:   15 * time.Second,
		ResponseHeaderTimeout: 30 * time.Second,
		DisableCompression:    true,
		DisableKeepAlives:     true,
	}
	return downloadVia(tr, address, destination, limit)
}

func downloadVia(tr http.RoundTripper, address, destination string, limit int64) error {
	if limit < 1 || limit > 256<<20 {
		return errors.New("Invalid download size limit.")
	}
	timeout := 15 * time.Minute
	if limit <= maxState {
		timeout = 6 * time.Second
	}
	ctx, cancel := context.WithTimeout(context.Background(), timeout)
	defer cancel()
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, address, nil)
	if err != nil || !allowedDownload(req.URL) {
		return errDownloadHost
	}
	req.Header.Set("User-Agent", "SLEX-Tiled/1.4.0")
	req.Header.Set("Accept-Encoding", "identity")
	client := http.Client{Transport: tr, CheckRedirect: func(next *http.Request, via []*http.Request) error {
		if len(via) > 2 {
			return errRedirectCount
		}
		if !allowedDownload(next.URL) {
			return errDownloadHost
		}
		// Signed release URLs must never appear in a subsequent Referer.
		next.Header.Del("Referer")
		return nil
	}}
	resp, err := client.Do(req)
	if err != nil {
		// Never print the underlying URL error. It can contain a signed query.
		var cert *tls.CertificateVerificationError
		var timeout net.Error
		switch {
		case errors.Is(err, errDownloadHost):
			return errDownloadHost
		case errors.Is(err, errRedirectCount):
			return errRedirectCount
		case errors.As(err, &cert):
			return errors.New("Could not verify GitHub's TLS certificate. Check the system date and network.")
		case errors.As(err, &timeout) && timeout.Timeout():
			return errors.New("Timed out connecting to GitHub. Try again later.")
		default:
			return errors.New("Could not reach GitHub. Check your Internet connection and try again.")
		}
	}
	defer resp.Body.Close()
	switch resp.StatusCode {
	case http.StatusOK:
	case http.StatusNotFound:
		return errors.New("The requested GitHub release or catalog was not found. Check again later.")
	case http.StatusForbidden, http.StatusTooManyRequests:
		return errors.New("GitHub denied or rate-limited this download. Check again later.")
	default:
		return fmt.Errorf("GitHub returned HTTP %d. Try again later.", resp.StatusCode)
	}
	if resp.ContentLength > limit {
		return errors.New("Download exceeds the allowed size.")
	}
	out, err := os.OpenFile(destination, os.O_EXCL|os.O_CREATE|os.O_WRONLY, 0600)
	if err != nil {
		return fmt.Errorf("Cannot create update file: %w", err)
	}
	complete := false
	defer func() {
		if !complete {
			out.Close()
			os.Remove(destination)
		}
	}()
	idle := time.AfterFunc(45*time.Second, cancel)
	defer idle.Stop()
	var n int64
	buf := make([]byte, 64<<10)
	// Read one extra byte to reject a chunked body over the limit without
	// storing any excess data in the staging folder.
	body := io.LimitReader(resp.Body, limit+1)
	for {
		got, readErr := body.Read(buf)
		if got > 0 {
			idle.Reset(45 * time.Second)
			n += int64(got)
			if n > limit {
				return errors.New("Download exceeds the allowed size.")
			}
			if _, err = out.Write(buf[:got]); err != nil {
				return fmt.Errorf("Could not save the download: %w", err)
			}
		}
		if readErr == io.EOF {
			break
		}
		if ctx.Err() != nil {
			return errors.New("GitHub download timed out. Try again later.")
		}
		if readErr != nil {
			return errors.New("Download interrupted. Check your connection and retry.")
		}
	}
	if n == 0 || resp.ContentLength >= 0 && n != resp.ContentLength {
		return errors.New("Incomplete GitHub download. Please retry.")
	}
	if err = out.Close(); err != nil {
		return fmt.Errorf("Could not finish saving the download: %w", err)
	}
	complete = true
	return nil
}
