package main

import (
	"archive/zip"
	"bytes"
	"crypto/aes"
	"crypto/cipher"
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
)

const (
	Version     = "1.0"
	ModExe      = "PvZ Overgrave.exe"
	OriginalSHA = "8e8eea73a85d7af311755708f5daf2786650cf3c032188b8315fcf99858c8342"
)

var errVersion = errors.New("version")

// keyFrom turns the player's own game exe into the key that opens the mod data.
// Without the original game the installer contains nothing usable.
func keyFrom(exe []byte) cipher.AEAD {
	k := sha256.Sum256(append([]byte("overgrave"), exe...))
	b, _ := aes.NewCipher(k[:])
	g, _ := cipher.NewGCM(b)
	return g
}

// findOriginal looks for the supported game exe in a folder, under any name.
func findOriginal(dir string) ([]byte, error) {
	es, err := os.ReadDir(dir)
	if err != nil {
		return nil, err
	}
	seen := false
	for _, e := range es {
		n := strings.ToLower(e.Name())
		if e.IsDir() || !strings.HasSuffix(n, ".exe") || n == strings.ToLower(ModExe) {
			continue
		}
		if i, err := e.Info(); err != nil || i.Size() > 20<<20 {
			continue
		}
		b, err := os.ReadFile(filepath.Join(dir, e.Name()))
		if err != nil {
			continue
		}
		s := sha256.Sum256(b)
		if hex.EncodeToString(s[:]) == OriginalSHA {
			return b, nil
		}
		if strings.Contains(n, "plants") || strings.Contains(n, "pvz") {
			seen = true
		}
	}
	if seen {
		return nil, errVersion
	}
	return nil, os.ErrNotExist
}

func exists(p string) bool { _, e := os.Stat(p); return e == nil }

func skip(rel string) bool {
	l := strings.ToLower(filepath.ToSlash(rel))
	top := strings.SplitN(l, "/", 2)[0]
	return top == "userdata" || top == "ovgrdata" || top == "source" || l == "crash.txt" || l == strings.ToLower(Marker) || l == "main_backup.pak" || l == "main_2.pak" ||
		(!strings.Contains(l, "/") && (strings.HasSuffix(l, ".zip") || strings.HasPrefix(l, "overgrave-")))
}

// copyGame copies the original folder; it only ever reads from src.
func copyGame(src, dst string, step func(string)) error {
	return filepath.WalkDir(src, func(p string, d os.DirEntry, err error) error {
		if err != nil {
			return err
		}
		rel, _ := filepath.Rel(src, p)
		if rel == "." {
			return os.MkdirAll(dst, 0o755)
		}
		if skip(rel) {
			if d.IsDir() {
				return filepath.SkipDir
			}
			return nil
		}
		to := filepath.Join(dst, rel)
		if d.IsDir() {
			return os.MkdirAll(to, 0o755)
		}
		if !d.Type().IsRegular() {
			return nil
		}
		step(rel)
		in, err := os.Open(p)
		if err != nil {
			return err
		}
		defer in.Close()
		out, err := os.Create(to)
		if err != nil {
			return err
		}
		if _, err = io.Copy(out, in); err != nil {
			out.Close()
			return err
		}
		return out.Close()
	})
}

// unpack opens main.pak, since the game would otherwise prefer it over the mod's loose files.
func unpack(dir string, step func(string)) error {
	pak := filepath.Join(dir, "main.pak")
	if !exists(pak) {
		return nil
	}
	b, err := os.ReadFile(pak)
	if err != nil {
		return err
	}
	for i := range b {
		b[i] ^= 0xF7
	}
	bad := errors.New("main.pak повреждён или другого вида")
	if len(b) < 9 || binary.LittleEndian.Uint32(b) != 0xBAC04AC0 {
		return bad
	}
	type rec struct {
		name string
		size int
	}
	var rs []rec
	p := 8
	for {
		if p >= len(b) {
			return bad
		}
		f := b[p]
		p++
		if f&0x80 != 0 {
			break
		}
		if p >= len(b) || p+1+int(b[p])+12 > len(b) {
			return bad
		}
		n := int(b[p])
		name := strings.ReplaceAll(string(b[p+1:p+1+n]), "\\", "/")
		p += 1 + n
		rs = append(rs, rec{name, int(binary.LittleEndian.Uint32(b[p:]))})
		p += 12
	}
	for _, r := range rs {
		if r.size < 0 || p+r.size > len(b) || !filepath.IsLocal(filepath.FromSlash(r.name)) {
			return bad
		}
		to := filepath.Join(dir, filepath.FromSlash(r.name))
		if !exists(to) {
			step(r.name)
			if err := os.MkdirAll(filepath.Dir(to), 0o755); err != nil {
				return err
			}
			if err := os.WriteFile(to, b[p:p+r.size], 0o644); err != nil {
				return err
			}
		}
		p += r.size
	}
	return os.Rename(pak, filepath.Join(dir, "main_backup.pak"))
}

func open(data, exe []byte) (*zip.Reader, error) {
	g := keyFrom(exe)
	if len(data) < g.NonceSize() {
		return nil, errors.New("установщик собран без данных мода")
	}
	z, err := g.Open(nil, data[:g.NonceSize()], data[g.NonceSize():], nil)
	if err != nil {
		return nil, errors.New("данные мода повреждены, скачай установщик заново")
	}
	return zip.NewReader(bytes.NewReader(z), int64(len(z)))
}

func apply(data, exe []byte, dst string, step func(string)) error {
	zr, err := open(data, exe)
	if err != nil {
		return err
	}
	for _, f := range zr.File {
		if !filepath.IsLocal(filepath.FromSlash(f.Name)) {
			return fmt.Errorf("плохое имя файла: %s", f.Name)
		}
		step(f.Name)
		r, err := f.Open()
		if err != nil {
			return err
		}
		b, err := io.ReadAll(r)
		r.Close()
		if err != nil {
			return err
		}
		to := filepath.Join(dst, filepath.FromSlash(f.Name))
		if err := os.MkdirAll(filepath.Dir(to), 0o755); err != nil {
			return err
		}
		if err := os.WriteFile(to, b, 0o644); err != nil {
			return err
		}
	}
	return nil
}

// count foresees how many files the progress bar will see.
func count(data, exe []byte, src string, update bool) (n int) {
	if zr, err := open(data, exe); err == nil {
		n = len(zr.File)
	}
	if !update {
		filepath.WalkDir(src, func(p string, d os.DirEntry, err error) error {
			if err != nil {
				return nil
			}
			if rel, _ := filepath.Rel(src, p); rel != "." && skip(rel) {
				if d.IsDir() {
					return filepath.SkipDir
				}
				return nil
			}
			if d.Type().IsRegular() {
				n++
			}
			return nil
		})
		if exists(filepath.Join(src, "main.pak")) {
			n += 2400
		}
	}
	return
}

func writable(dir string) bool {
	f, err := os.CreateTemp(dir, "ovgr")
	if err != nil {
		return false
	}
	f.Close()
	os.Remove(f.Name())
	return true
}

// plan picks where the mod goes: an existing mod folder is updated in place, an original gets a copy beside it.
func plan(src, home string) (dst string, update bool) {
	if exists(filepath.Join(src, ModExe)) {
		return src, true
	}
	par := filepath.Dir(src)
	if par == src || !writable(par) {
		par = filepath.Join(home, "Games")
	}
	dst = filepath.Join(par, "PvZ Overgrave")
	for i := 2; exists(dst) && !exists(filepath.Join(dst, ModExe)); i++ {
		dst = filepath.Join(par, fmt.Sprintf("PvZ Overgrave %d", i))
	}
	return dst, exists(filepath.Join(dst, ModExe))
}

func install(data, exe []byte, src, dst string, update bool, step func(string)) error {
	if _, err := open(data, exe); err != nil {
		return err
	}
	if !update {
		if err := copyGame(src, dst, step); err != nil {
			return err
		}
	}
	if err := unpack(dst, step); err != nil {
		return err
	}
	return apply(data, exe, dst, step)
}
