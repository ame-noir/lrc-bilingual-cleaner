# Changelog

## 0.1.0

- Initial release.
- Web version (`index.html`): paste or drop a `.lrc` file, preview, download.
- CLI (`lrc-clean`): batch cleaning, `--in-place`, `--output-dir`,
  `--check`, `--strip-credits`, stdin/stdout.
- Encoding auto-detection for UTF-8, UTF-16, GBK/GB18030 and Big5 inputs.
- Rule: strip timestamps only from Chinese translation lines; Japanese
  lines containing kana, English lines, credit lines and metadata are
  left untouched.
