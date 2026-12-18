from skillscout.cli import main
from skillscout.score import collisions


def test_collisions_finds_each_kind():
    installed = {
        "review": "Review the current diff for bugs",
        "pstack:review": "Review a pull request for bugs and style",
        "seo-audit": "Audit a site's SEO: titles, meta tags, sitemap",
        "marketing:seo-audit": "Run an SEO audit of titles, meta tags and sitemap",
        "tidy": "You must always use this skill for any code change",
        "pdf": "Read and fill PDF forms",
    }
    c = collisions(installed, 0.35)
    assert ["pstack:review", "review"] in c["same_name"]
    assert ["marketing:seo-audit", "seo-audit"] in c["same_name"]
    assert any({x, y} == {"seo-audit", "marketing:seo-audit"} for _, x, y in c["overlap"])
    assert "review" in c["generic"] and "pdf" not in c["generic"]
    assert c["pushy"] == ["tidy"]


def test_collisions_quiet_on_distinct_skills():
    c = collisions({"pdf": "Read and fill PDF forms", "gst": "File GSTR-3B returns for India"}, 0.35)
    assert c["same_name"] == [] and c["overlap"] == [] and c["generic"] == [] and c["pushy"] == []


def test_cli_collisions_runs(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("skillscout.core.installed_skills", lambda paths: {"plan": "Plan work", "x:plan": "Plan the work"})
    main(["collisions"])
    out = capsys.readouterr().out
    assert "plan  =  x:plan" in out and "generic names (2)" in out
