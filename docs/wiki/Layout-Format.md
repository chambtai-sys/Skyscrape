# Layout Format

A layout is 4 ANSI rows — number (13 keys), top (13), home (11),
bottom (10). Each key has a `base` legend and optional `shift`
(derived when omitted: letters uppercase, `1`→`!`, `;`→`:`, …).

## JSON (canonical)

```json
{
  "name": "My Layout",
  "author": "Perseu",
  "description": "Colemak with a twist",
  "rows": [
    ["`", "1", "2", "..."],
    [{"base": "q", "shift": "Q"}, "w", "f"],
    ["a", "r", "s"],
    ["z", "x", "c"]
  ]
}
```

Keys may be strings, `[base, shift]` pairs, or `{base, shift}` objects.
Start from a preset with `skyscrape init`, edit, then
`skyscrape view my-layout.json`. Full examples live in `examples/`.

## Visual text (.txt)

One row per line, space-separated tokens, `base/shift` for explicit
shift legends. `#` lines are comments; `# name: Foo` names the layout.

```text
# name: Tiny Test
` 1/! 2/@ 3/# 4/$ 5/% 6/^ 7/& 8/* 9/( 0/) -/_ =/+
q w e r t y u i o p [ ] \
a s d f g h j k l ; '
z x c v b n m , . /
```

## Shared schema

The PowerShell edition reads the same presets from
`powershell/presets.json` (name → 4 base-row strings) and exports the
same JSON shape. Validation warns about duplicate/missing letters.
