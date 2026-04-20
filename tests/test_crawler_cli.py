import subprocess
import sys


def test_crawler_rejects_unknown_source_group():
    result = subprocess.run(
        [
            sys.executable,
            "skills/lrz-linux-cluster/scripts/crawl_lrz_docs.py",
            "--source-group",
            "unknown",
            "--manifest",
            "skills/lrz-linux-cluster/corpus/manifest.example.json",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 2
    assert "Unknown source group" in result.stderr
