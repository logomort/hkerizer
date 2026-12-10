#!/usr/bin/env python3
"""HKerizer interactive change-page HTML generator (zero external dependencies).

Input format (stdin or file, UTF-8):
  Plain paragraphs separated by blank lines. Single newlines inside a paragraph
  become <br>. Mark each edit inline as:

    [[原文 => 選項1|選項2|選項3 :: 簡短原因]]

  Rules:
  - First option is the default final wording.
  - Use `DEL` as an option to offer "刪去" (value="").
    - Pure deletion:  [[空泛套話。 => DEL :: 空泛套話]]
    - Rewrite or del: [[誇張原句。 => 平實改寫。|DEL :: 用語誇張]]
  - "保留原文" (or "保留原文：…" for short terms <= 8 chars) is appended automatically.
  - Also supports `--json` input:
      {"paragraphs": [["plain", {"orig": "...", "options": ["...", "DEL"], "note": "..."}]]}
"""

import argparse
import html
import json
import re
import sys

TOKEN_RE = re.compile(r"\[\[(.+?)\s*=>\s*(.*?)\s*::\s*(.+?)\]\]", re.DOTALL)

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-HK">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root{{--bg:#ffffff;--fg:#1f2328;--muted:#59636e;--border:#d0d7de;--btn-bg:#f6f8fa;--btn-active:#1f2328;--btn-active-fg:#ffffff;--chg-bg:#d8f0dc;--kept-bg:#f3e8c8;--del-fg:#b42318;--tip-bg:#222222;--tip-fg:#ffffff}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0d1117;--fg:#e6edf3;--muted:#8b949e;--border:#30363d;--btn-bg:#161b22;--btn-active:#e6edf3;--btn-active-fg:#0d1117;--chg-bg:#1b4721;--kept-bg:#4d3b0b;--del-fg:#ff7b72;--tip-bg:#f0f6fc;--tip-fg:#0d1117}}}}
*{{box-sizing:border-box}}
body{{margin:0;padding:20px;background:var(--bg);color:var(--fg);font:16px/1.8 -apple-system,BlinkMacSystemFont,"PingFang HK","Noto Sans TC","Microsoft JhengHei",sans-serif}}
.wrap{{max-width:760px;margin:0 auto}}
.bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}}
.bar button{{padding:6px 12px;border:1px solid var(--border);border-radius:6px;background:var(--btn-bg);color:var(--fg);font:inherit;font-size:14px;cursor:pointer}}
.bar button[aria-pressed=true]{{background:var(--btn-active);color:var(--btn-active-fg);border-color:var(--btn-active);font-weight:600}}
#copy{{margin-left:auto}}
.key{{margin:0 0 16px;padding-bottom:10px;border-bottom:1px solid var(--border);color:var(--muted);font-size:13px;font-style:italic}}
#draft p{{margin:0 0 1em}}
.chg{{position:relative;display:inline;border-radius:4px;padding:1px 2px;background:var(--chg-bg)}}
.chg select{{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font:inherit}}
.chg.del{{background:none;color:var(--del-fg);text-decoration:line-through}}
.chg.kept{{background:var(--kept-bg)}}
.chg:focus-within{{outline:2px solid #1a73e8}}
#draft:not(.mark) .chg{{background:none;color:inherit;text-decoration:none;outline:0;padding:0}}
#draft.clean .chg.del,#draft:not(.mark) select{{display:none}}
#draft.mark .chg:hover::after,#draft.mark .chg:focus-within::after{{content:attr(data-note);position:absolute;left:0;top:calc(100% + 4px);z-index:10;width:max-content;max-width:280px;background:var(--tip-bg);color:var(--tip-fg);font-size:13px;line-height:1.45;padding:5px 9px;border-radius:5px;pointer-events:none;text-decoration:none;box-shadow:0 2px 8px rgba(0,0,0,.2)}}
</style>
</head>
<body>
<div class="wrap">
<div class="bar">
<button type="button" data-v="mark" aria-pressed="true">標示改動</button>
<button type="button" data-v="clean" aria-pressed="false">定稿</button>
<button type="button" data-v="orig" aria-pressed="false">原文</button>
<button type="button" id="copy">複製定稿</button>
</div>
<p class="key">綠底：已改寫，按一下可選擇其他寫法。紅色刪除線：建議刪去，按一下可保留。黃底：保留原文。把滑鼠移到改動處或點按，可查看依據。</p>
<div id="draft" class="mark">
{body}
</div>
</div>
<script>
const d=document.getElementById('draft'),s=[...d.querySelectorAll('select')],b=[...document.querySelectorAll('[data-v]')],cp=document.getElementById('copy');
const r=x=>{{const o=d.className==='orig',v=o?x.dataset.orig:x.value,c=x.parentNode;c.firstChild.textContent=v||x.dataset.orig;c.classList.toggle('del',!o&&v==='');c.classList.toggle('kept',!o&&v===x.dataset.orig)}};
s.forEach(x=>{{x.before(document.createElement('span'));x.onchange=()=>r(x);r(x)}});
b.forEach(y=>y.onclick=()=>{{d.className=y.dataset.v;s.forEach(r);b.forEach(z=>z.setAttribute('aria-pressed',String(z===y)))}});
cp.onclick=async()=>{{
  const c=d.cloneNode(true);
  c.querySelectorAll('.chg').forEach((x,i)=>x.replaceWith(document.createTextNode(s[i].value)));
  const txt=[...c.querySelectorAll('p')].map(p=>p.innerText).join('\\n\\n').trim();
  try{{await navigator.clipboard.writeText(txt);cp.textContent='已複製定稿';setTimeout(()=>cp.textContent='複製定稿',1500)}}
  catch(_){{const t=document.createElement('textarea');t.value=txt;document.body.appendChild(t);t.select();document.execCommand('copy');t.remove();cp.textContent='已複製定稿';setTimeout(()=>cp.textContent='複製定稿',1500)}}
}};
</script>
</body>
</html>
"""


def render_edit(orig: str, options: list[str], note: str) -> str:
    esc_orig = html.escape(orig, quote=True)
    esc_note = html.escape(note.strip(), quote=True)
    opt_tags: list[str] = []
    has_orig = False
    for raw in options:
        opt = raw.strip()
        if opt == "DEL" or opt == "":
            opt_tags.append('<option value="">刪去</option>')
        else:
            if opt == orig:
                has_orig = True
            esc_opt = html.escape(opt, quote=True)
            opt_tags.append(f'<option value="{esc_opt}">{esc_opt}</option>')
    if not has_orig:
        keep_label = f"保留原文：{orig}" if len(orig) <= 8 else "保留原文"
        opt_tags.append(
            f'<option value="{esc_orig}">{html.escape(keep_label, quote=True)}</option>'
        )
    return (
        f'<span class="chg" data-note="{esc_note}">'
        f'<select data-orig="{esc_orig}">{"".join(opt_tags)}</select>'
        f"</span>"
    )


def render_plain(text: str) -> str:
    return html.escape(text, quote=False).replace("\n", "<br>")


def render_markup(text: str) -> str:
    normalized = text.replace("\r\n", "\n").strip()
    if not normalized:
        return ""
    paragraphs = re.split(r"\n{2,}", normalized)
    out: list[str] = []
    for para in paragraphs:
        parts: list[str] = []
        pos = 0
        for m in TOKEN_RE.finditer(para):
            if m.start() > pos:
                parts.append(render_plain(para[pos : m.start()]))
            orig = m.group(1)
            opts_raw = m.group(2)
            note = m.group(3)
            opts = [o for o in opts_raw.split("|")] if opts_raw.strip() else ["DEL"]
            parts.append(render_edit(orig, opts, note))
            pos = m.end()
        if pos < len(para):
            parts.append(render_plain(para[pos:]))
        out.append(f"<p>{''.join(parts)}</p>")
    return "\n".join(out)


def render_json(raw: str) -> str:
    data = json.loads(raw)
    paragraphs = data.get("paragraphs", [])
    out: list[str] = []
    for para in paragraphs:
        parts: list[str] = []
        for item in para:
            if isinstance(item, str):
                parts.append(render_plain(item))
            else:
                parts.append(
                    render_edit(
                        item["orig"],
                        item.get("options", ["DEL"]),
                        item.get("note", ""),
                    )
                )
        out.append(f"<p>{''.join(parts)}</p>")
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build HKerizer interactive change-page HTML.")
    parser.add_argument("-i", "--input", help="Input file path (defaults to stdin)")
    parser.add_argument("-o", "--output", help="Output HTML path (defaults to stdout)")
    parser.add_argument("--title", default="HKerizer 改動頁面", help="HTML document title")
    parser.add_argument("--json", action="store_true", help="Parse input as JSON instead of inline markup")
    args = parser.parse_args()

    raw = open(args.input, "r", encoding="utf-8").read() if args.input else sys.stdin.read()
    body = render_json(raw) if args.json else render_markup(raw)
    doc = HTML_TEMPLATE.format(title=html.escape(args.title, quote=True), body=body)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(doc)
    else:
        sys.stdout.write(doc)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
