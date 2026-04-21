from pathlib import Path


def test_skill_frontmatter_and_references_exist():
    skill = Path("skills/lrz-linux-cluster/SKILL.md").read_text(encoding="utf-8")
    assert "name: lrz-linux-cluster" in skill
    assert "search_lrz_docs.py" in skill
    for name in [
        "access-login.md",
        "ssh-2fa.md",
        "slurm-jobs.md",
        "filesystems.md",
        "software-modules.md",
        "policies.md",
        "data-transfer.md",
        "troubleshooting.md",
    ]:
        assert Path("skills/lrz-linux-cluster/references", name).exists()
