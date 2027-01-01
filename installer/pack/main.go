// pack builds mod.dat: go run ./pack <original exe> <release folder> <mod.dat>
package main

import (
	"archive/zip"
	"bytes"
	"compress/flate"
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"crypto/sha256"
	"io"
	"os"
	"path/filepath"
)

func must(e error) {
	if e != nil {
		panic(e)
	}
}
func main() {
	exe, err := os.ReadFile(os.Args[1])
	must(err)
	var b bytes.Buffer
	z := zip.NewWriter(&b)
	z.RegisterCompressor(zip.Deflate, func(w io.Writer) (io.WriteCloser, error) { return flate.NewWriter(w, 9) })
	must(filepath.WalkDir(os.Args[2], func(p string, d os.DirEntry, e error) error {
		must(e)
		rel, _ := filepath.Rel(os.Args[2], p)
		if d.IsDir() {
			if rel == "source" {
				return filepath.SkipDir
			}
			return nil
		}
		f, e := os.ReadFile(p)
		must(e)
		w, e := z.Create(filepath.ToSlash(rel))
		must(e)
		_, e = w.Write(f)
		return e
	}))
	must(z.Close())
	k := sha256.Sum256(append([]byte("overgrave"), exe...))
	c, _ := aes.NewCipher(k[:])
	g, _ := cipher.NewGCM(c)
	n := make([]byte, g.NonceSize())
	_, err = rand.Read(n)
	must(err)
	must(os.WriteFile(os.Args[3], append(n, g.Seal(nil, n, b.Bytes(), nil)...), 0o644))
}
