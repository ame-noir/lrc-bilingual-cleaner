# LRC Bilingual Cleaner · 双语歌词清理

Clean up bilingual `.lrc` lyric files for players like
[NeriPlayer](https://github.com/cwuom/NeriPlayer): strip the timestamp from
Chinese translation lines so the translation displays under the original
line, and leave everything else exactly as it was.

清理双语 `.lrc` 歌词文件：只去掉中文翻译行的时间戳，让译文显示在原文行下方；
原文行、制作信息行和元数据原样不动。

## Before / After · 处理前 / 处理后

```diff
  [ti:示例歌曲]
  [00:01.00]作词：某人
  [00:12.34]心魅かれてく
- [00:12.34]被你深深吸引
+ 被你深深吸引
  [00:15.00]君と出会ったとき
- [00:15.00]与你相遇的那一刻
+ 与你相遇的那一刻
```

## Rules · 清理规则

A line's timestamp is removed **only** when all of these hold:

1. The line starts with one or more LRC timestamps (`[mm:ss.xx]`).
2. The text contains Chinese characters.
3. The text contains **no** hiragana or katakana — so Japanese original
   lines keep their timestamp even when they contain kanji
   (e.g. `心魅かれてく`).
4. The line is not a credit line (`作词：` / `作曲：` / `编曲：` / ...).

English lines, metadata tags (`[ti:]`, `[ar:]`, `[offset:]`) and lines
without timestamps are never modified. Line order and line endings
(LF / CRLF) are preserved, and running the tool twice changes nothing the
second time.

> Known limitation: a Japanese line written purely in kanji with no kana at
> all cannot be distinguished from a Chinese line by text alone, so it is
> treated as a translation.

## Web version · 网页版

Open [`index.html`](index.html) in any browser — no install, no upload,
everything runs locally. Paste or drop a `.lrc` file, preview the result,
and download the cleaned file.

直接用浏览器打开 `index.html` 即可：粘贴或拖入 `.lrc`，预览后下载，
文件不会上传到任何服务器。

## CLI · 命令行

Requires Python 3.10+. No third-party dependencies.

```bash
pip install .            # or: pipx install .

lrc-clean song.lrc                 # writes song.cleaned.lrc
lrc-clean --in-place *.lrc         # rewrite in place (batch supported)
lrc-clean -o cleaned/ a.lrc b.lrc  # write copies into a directory
cat song.lrc | lrc-clean -         # stdin -> stdout
lrc-clean --check song.lrc         # exit 1 if anything would change
lrc-clean --strip-credits song.lrc # also strip 作词/作曲/... lines
```

Input encoding is auto-detected (UTF-8, UTF-16, GBK/GB18030, Big5);
output is always UTF-8.

## Development

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
