"""Generate an offline, progressively enhanced catalog from the result records."""
from html import escape
from pathlib import Path
from string import Template


def diagram():
    """Draw one admissible matching for the uniform model of VB-004."""
    sequence = list("AGUGACCUGAGUCACUAGAGGAUCUCUAAGCGUC")
    pairs = [(0, 33), (1, 32), (2, 31), (3, 30), (4, 29), (5, 16), (6, 15),
             (7, 14), (8, 13), (18, 28), (19, 27), (20, 26), (21, 25)]
    paired = set()
    arcs = []
    for left, right in pairs:
        if left in paired or right in paired or right - left < 4:
            raise ValueError("invalid RNA pair")
        if any(left < a < right < b for a, b in pairs):
            raise ValueError("crossing RNA pair")
        paired.update([left, right])
        sequence[right] = {"A": "U", "U": "A", "G": "C", "C": "G"}[sequence[left]]
        r = (right - left) * 6
        arcs.append(f'<path d="M{12 + left*12} 156 a{r} {r*.73:.2f} 0 0 1 {2*r} 0"/>')
    nodes = []
    for i, letter in enumerate(sequence):
        x = 12 + 12 * i
        color = "currentColor" if i in paired else "#87929e"
        nodes.append(f'<circle cx="{x}" cy="156" r="2.8" fill="{color}"/>'
                     f'<text x="{x}" y="175" fill="{color}">{letter}</text>')
    return ('<svg viewBox="0 0 420 184" role="img" aria-label="Thirteen noncrossing pairs '
            'on 34 positions of an illustrative RNA sequence" xmlns="http://www.w3.org/2000/svg">'
            '<path d="M5 156H415" stroke="#a1acb9"/>'
            '<g fill="none" stroke="currentColor" stroke-width="1.65">' + "".join(arcs) + '</g>'
            '<g text-anchor="middle" font-size="10" font-family="monospace">' + "".join(nodes) + '</g></svg>')


ROW = Template("""        <details id="$id" data-kind="$kind" data-slug="$slug" data-keywords="$keywords">
          <summary class="grid">
            <span class="identifier">$id</span>
            <span class="title">$title</span>
            <span class="claim">$display</span>
            <span class="review">$check<span>$review</span></span>
            <span aria-hidden="true" class="toggle"></span>
          </summary>
          <div class="body">
            <p>$scope</p>
            <div class="refs">
              <a href="$repo/tree/main/results/$slug/">Read and reproduce ↗</a>
              <a href="$repo/blob/main/results/$slug/$entry">Evidence ↗</a>
              <a href="$repo/blob/main/results/$slug/SHA256SUMS">Checksums ↗</a>
              $version
            </div>
            <div class="citation"><cite>$citation</cite><button type="button" class="copy" hidden aria-live="polite">Copy citation</button></div>
          </div>
        </details>""")


def make_page(rows, releases, repo):
    versions = {key: v for v in releases for key in v["results"]}
    rendered = []
    for row in sorted(rows, key=lambda r: int(r["id"][3:]), reverse=True):
        data = {k: escape(v) for k, v in row.items() if isinstance(v, str)}
        data["keywords"] = escape(" ".join(row["keywords"]))
        display = data["claim"]
        if " ≥ " in display and " = " in display:
            exact, value = display.split(" = ", 1)
            display = exact + f" <small>= {value}</small>"
        if data["id"] == "VB-005":
            display = display.replace("λc", "λ<sub>c</sub>")
        if " for K(y,z)" in display:
            summary, kernel = display.split(" for ", 1)
            display = f"{summary} <small>for {kernel}</small>"
        version = versions.get(row["id"])
        if version:
            tag, ref = version["tag"], version["commit"]
            link = f'<a href="{repo}/releases/tag/{tag}">{tag} · {version["at"][:10]} ↗</a>'
            label = f'{tag}, {version["at"][:10]}'
        else:
            ref, label, link = "main", "working version", ""
        citation = (f'Smith, E. (curator). {data["title"]}. Verifiable Biology, '
                    f'{data["id"]}, {label}. {repo}/tree/{ref}/results/{data["slug"]}')
        rendered.append(ROW.substitute(data, display=display, citation=citation, version=link, repo=repo))
    kinds = "".join(f"<option>{escape(k)}</option>" for k in sorted({r["kind"] for r in rows}))
    page = Path(__file__).with_name("page.html").read_text(encoding="utf-8")
    return (page.replace("@REPO@", repo).replace("@COUNT@", str(len(rows)))
            .replace("@KINDS@", kinds).replace("@DIAGRAM@", diagram()).replace("@ROWS@", "\n".join(rendered)))
