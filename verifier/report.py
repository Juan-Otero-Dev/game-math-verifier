"""Write the results as one plain HTML page that a reviewer can read without running anything."""
from html import escape


def page(results):
    sections = "\n".join(section(r) for r in results)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Game math verifier report</title>
<style>
  body {{ font: 16px/1.5 system-ui, sans-serif; max-width: 60rem; margin: 2rem auto; padding: 0 1rem; color: #1a1a1a; }}
  table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
  th, td {{ text-align: left; vertical-align: top; padding: .5rem; border-bottom: 1px solid #ddd; }}
  .pass {{ color: #0a6b2d; font-weight: 600; }}
  .fail {{ color: #a3140f; font-weight: 600; }}
</style>
</head>
<body>
<header>
<h1>Game math verifier report</h1>
<p>Each game is checked four ways: its exact math, a seeded simulation, the symbol mix on every reel and the random
numbers behind the spins. A test fails when its p-value is under 0.01, the level NIST SP 800-22 uses.</p>
</header>
<main>
{sections}
</main>
<footer><p>A portfolio project, not a certified lab tool. Every game here is invented.</p></footer>
</body>
</html>
"""


def section(result):
    verdict = ("Pass. The device behaves the way its par sheet says it will." if result.passed else
               "Fail. The device does not match its par sheet; see the failed rows below.")
    rows = "\n".join(
        f'<tr><th scope="row">{escape(c.name)}</th>'
        f'<td class="{"pass" if c.passed else "fail"}">{"Pass" if c.passed else "Fail"}</td>'
        f"<td>{escape(c.detail)}</td></tr>"
        for c in result.checks)
    t, run = result.theory, result.run
    return f"""<section>
<h2>{escape(result.game.name)}</h2>
<p class="{"pass" if result.passed else "fail"}">{verdict}</p>
<table>
<caption>Checks for {escape(result.game.name)}, seed {run.seed}</caption>
<thead><tr><th scope="col">Check</th><th scope="col">Result</th><th scope="col">Detail</th></tr></thead>
<tbody>
{rows}
</tbody>
</table>
<p>Par sheet math: return to player {t.rtp:.4%}, hit rate {t.hit_rate:.2%}, standard deviation of one spin
{t.variance ** .5:.2f} credits.</p>
</section>"""
