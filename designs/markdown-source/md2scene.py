#!/usr/bin/env python3
"""md2scene — minimal, sanitized Markdown -> HTML for scene overlays.

Clean-room absorption of the OBS Markdown Source pattern (markdown typed
or from file -> HTML browser source, CSS styled, live-updating task
lists). No plugin code. The scene.html in this folder carries a JS mirror
of this parser with identical rules; this module is the authoring-time
tool (validate a rundown .md, emit HTML fragment, run unit checks).

Supported subset (deliberately small, deterministic):
  # .. ###### headings          **bold**  *italic*  `code`
  - / * unordered lists         1. ordered lists
  - [ ] / - [x] task items      [text](url) links (http/https/mailto only)
  | tables | with |---| row     > blockquote
  ``` fenced code blocks ```    --- horizontal rule
  paragraphs

Sanitization: raw HTML is ESCAPED by default. allow_html=True passes
raw HTML through (author-trusted input only). Link schemes outside
http/https/mailto are rendered as plain text.

Task items render as ONE checkbox + label — never bullet+checkbox
(the double-marker bug reported against the OBS plugin).

Usage:
  python3 md2scene.py rundown.md [--allow-html]   # HTML to stdout
  python3 md2scene.py --check                     # unit checks
"""
import html
import re
import sys

ALLOWED_SCHEMES = ("http://", "https://", "mailto:")

# ---------- inline ----------
_CODE = re.compile(r"`([^`]+)`")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD = re.compile(r"\*\*([^*]+)\*\*")
_ITALIC = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")


def _inline(text, allow_html):
    # protect code spans first
    stash = []

    def keep(m):
        stash.append("<code>" + html.escape(m.group(1)) + "</code>")
        return "\x00%d\x00" % (len(stash) - 1)

    text = _CODE.sub(keep, text)
    if not allow_html:
        text = html.escape(text, quote=False)

    def link(m):
        label, url = m.group(1), m.group(2)
        if url.lower().startswith(ALLOWED_SCHEMES):
            return '<a href="%s">%s</a>' % (html.escape(url, quote=True), label)
        return label  # unsafe scheme -> plain text, no anchor

    text = _LINK.sub(link, text)
    text = _BOLD.sub(r"<strong>\1</strong>", text)
    text = _ITALIC.sub(r"<em>\1</em>", text)
    for i, frag in enumerate(stash):
        text = text.replace("\x00%d\x00" % i, frag)
    return text


# ---------- block ----------
_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_TASK = re.compile(r"^[-*]\s+\[( |x|X)\]\s+(.*)$")
_UL = re.compile(r"^[-*]\s+(.*)$")
_OL = re.compile(r"^\d+[.)]\s+(.*)$")
_QUOTE = re.compile(r"^>\s?(.*)$")
_HR = re.compile(r"^(-{3,}|\*{3,}|_{3,})\s*$")
_TABLE_SEP = re.compile(r"^\|?[\s:|-]+\|?$")


def _cells(row):
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [c.strip() for c in row.split("|")]


def md_to_html(md, allow_html=False):
    lines = md.replace("\r\n", "\n").split("\n")
    out, i, task_idx = [], 0, 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        # fenced code
        if line.strip().startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # closing fence
            out.append("<pre><code>%s</code></pre>" % html.escape("\n".join(buf)))
            continue
        m = _HEADING.match(line)
        if m:
            lvl = len(m.group(1))
            out.append("<h%d>%s</h%d>" % (lvl, _inline(m.group(2), allow_html), lvl))
            i += 1
            continue
        if _HR.match(line.strip()):
            out.append("<hr>")
            i += 1
            continue
        # table: header row + separator row
        if "|" in line and i + 1 < len(lines) and _TABLE_SEP.match(lines[i + 1]) \
                and "-" in lines[i + 1]:
            head = _cells(line)
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(_cells(lines[i]))
                i += 1
            th = "".join("<th>%s</th>" % _inline(c, allow_html) for c in head)
            trs = "".join(
                "<tr>%s</tr>" % "".join(
                    "<td>%s</td>" % _inline(c, allow_html) for c in r)
                for r in rows)
            out.append("<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>"
                       % (th, trs))
            continue
        # blockquote (consecutive lines join)
        if _QUOTE.match(line):
            buf = []
            while i < len(lines) and _QUOTE.match(lines[i]):
                buf.append(_QUOTE.match(lines[i]).group(1))
                i += 1
            out.append("<blockquote>%s</blockquote>"
                       % _inline(" ".join(buf), allow_html))
            continue
        # lists (task / ul / ol, consecutive same-kind lines)
        if _TASK.match(line) or _UL.match(line) or _OL.match(line):
            ordered = bool(_OL.match(line)) and not _TASK.match(line)
            items = []
            while i < len(lines):
                t, u, o = _TASK.match(lines[i]), _UL.match(lines[i]), _OL.match(lines[i])
                if t:
                    checked = t.group(1).lower() == "x"
                    items.append(
                        '<li class="task%s" data-task-index="%d">'
                        '<span class="box" aria-hidden="true"></span>'
                        '<span class="task-label">%s</span></li>'
                        % (" done" if checked else "", task_idx,
                           _inline(t.group(2), allow_html)))
                    task_idx += 1
                elif ordered and o:
                    items.append("<li>%s</li>" % _inline(o.group(1), allow_html))
                elif not ordered and u:
                    items.append("<li>%s</li>" % _inline(u.group(1), allow_html))
                else:
                    break
                i += 1
            tag = "ol" if ordered else "ul"
            cls = ' class="tasks"' if any('class="task' in x for x in items) else ""
            out.append("<%s%s>%s</%s>" % (tag, cls, "".join(items), tag))
            continue
        # paragraph (join until blank / block start)
        buf = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() \
                and not _HEADING.match(lines[i]) and not _UL.match(lines[i]) \
                and not _OL.match(lines[i]) and not _QUOTE.match(lines[i]) \
                and not lines[i].strip().startswith("```"):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>%s</p>" % _inline(" ".join(buf), allow_html))
    return "\n".join(out)


# ---------- unit checks ----------
def check():
    cases = []

    def eq(name, md, want, allow_html=False):
        got = md_to_html(md, allow_html)
        cases.append((name, got == want, got, want))

    def has(name, md, needle, allow_html=False):
        got = md_to_html(md, allow_html)
        cases.append((name, needle in got, got, "contains " + needle))

    def lacks(name, md, needle, allow_html=False):
        got = md_to_html(md, allow_html)
        cases.append((name, needle not in got, got, "lacks " + needle))

    eq("h1", "# Morning Edition", "<h1>Morning Edition</h1>")
    eq("h3", "### Chairs", "<h3>Chairs</h3>")
    eq("bold-italic", "a **b** and *c*",
       "<p>a <strong>b</strong> and <em>c</em></p>")
    eq("code-span", "run `splice --go` now",
       "<p>run <code>splice --go</code> now</p>")
    eq("code-escapes-html", "`<b>x</b>`",
       "<p><code>&lt;b&gt;x&lt;/b&gt;</code></p>")
    eq("ul", "- one\n- two", "<ul><li>one</li><li>two</li></ul>")
    eq("ol", "1. one\n2. two", "<ol><li>one</li><li>two</li></ol>")
    # the plugin bug: task item must be checkbox+label, NO bullet marker text
    has("task-unchecked", "- [ ] check boxes",
        '<li class="task" data-task-index="0"><span class="box"')
    has("task-checked", "- [x] aired",
        '<li class="task done" data-task-index="0">')
    has("task-uppercase-x", "- [X] aired", 'class="task done"')
    lacks("task-no-bullet-char", "- [ ] check boxes", "•")
    lacks("task-no-literal-brackets", "- [ ] check boxes", "[ ]")
    eq("task-index-sequence", "- [ ] a\n- [x] b",
       '<ul class="tasks">'
       '<li class="task" data-task-index="0"><span class="box" aria-hidden="true">'
       '</span><span class="task-label">a</span></li>'
       '<li class="task done" data-task-index="1"><span class="box" aria-hidden="true">'
       '</span><span class="task-label">b</span></li></ul>')
    eq("table", "| Chair | Beat |\n|---|---|\n| Kaedra | fun |",
       "<table><thead><tr><th>Chair</th><th>Beat</th></tr></thead>"
       "<tbody><tr><td>Kaedra</td><td>fun</td></tr></tbody></table>")
    eq("blockquote", "> boxes first\n> always",
       "<blockquote>boxes first always</blockquote>")
    eq("fenced-code", "```\nif (a < b) {}\n```",
       "<pre><code>if (a &lt; b) {}</code></pre>")
    eq("hr", "---", "<hr>")
    eq("link-https", "[desk](https://example.com/desk)",
       '<p><a href="https://example.com/desk">desk</a></p>')
    lacks("link-javascript-blocked", "[x](javascript:alert(1))", "<a ")
    lacks("raw-html-escaped", "<script>alert(1)</script>", "<script>")
    has("raw-html-escaped-visible", "<b>hi</b>", "&lt;b&gt;hi&lt;/b&gt;")
    has("allow-html-passes", "<b>hi</b>", "<b>hi</b>", allow_html=True)
    eq("paragraph-join", "line one\nline two", "<p>line one line two</p>")
    eq("inline-in-heading", "## **G20** at Doral",
       "<h2><strong>G20</strong> at Doral</h2>")
    eq("inline-in-task", "- [ ] **Kaedra** filed",
       '<ul class="tasks"><li class="task" data-task-index="0">'
       '<span class="box" aria-hidden="true"></span>'
       '<span class="task-label"><strong>Kaedra</strong> filed</span></li></ul>')

    failed = [c for c in cases if not c[1]]
    for name, ok, got, want in cases:
        print(("PASS " if ok else "FAIL ") + name)
        if not ok:
            print("  got:  %r\n  want: %r" % (got, want))
    print("md2scene checks: %d/%d passed" % (len(cases) - len(failed), len(cases)))
    return 1 if failed else 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--check" in args:
        sys.exit(check())
    allow = "--allow-html" in args
    files = [a for a in args if not a.startswith("--")]
    src = open(files[0]).read() if files else sys.stdin.read()
    print(md_to_html(src, allow_html=allow))
