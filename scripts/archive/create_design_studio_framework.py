"""Create a CST Design Studio project shell for the protection workflow.

The current CST Python API access is sufficient to create and save a Design
Studio project. The detailed schematic population is documented in
reports/design_studio_setup_guide.md and remains the next automation target.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import cst.interface  # type: ignore


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "cst_projects" / "design_studio" / "front_vent_protection_framework.cst"
TOUCHSTONE = ROOT / "results" / "design_studio" / "enclosure_17port.s17p"
NOTES = ROOT / "cst_projects" / "design_studio" / "front_vent_protection_framework_notes.md"
LOG = ROOT / "reports" / "simulation_log.md"


def connect_or_new() -> cst.interface.DesignEnvironment:
    try:
        return cst.interface.DesignEnvironment.connect_to_any()
    except Exception:
        pass
    try:
        return cst.interface.DesignEnvironment.new(options=["--m"])
    except Exception:
        return cst.interface.DesignEnvironment.new()


def main() -> int:
    PROJECT.parent.mkdir(parents=True, exist_ok=True)
    env = connect_or_new()
    project = env.new_ds()
    project.save(str(PROJECT), include_results=False, allow_overwrite=True)
    project.close()

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    NOTES.write_text(
        "\n".join(
            [
                "# Design Studio front_vent protection framework",
                "",
                f"- Created: {now}",
                f"- Project shell: `{PROJECT}`",
                f"- S-parameter input block: `{TOUCHSTONE}`",
                "- Status: Design Studio project shell created and saved by CST Python API.",
                "- Next step: populate the schematic with the 17-port Touchstone block, double exponential source on Port 17, loads/probes on Port 1..16, and TVS/RC variants.",
                "- Boundary: this is not yet a completed Design Studio transient simulation.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(
            f"\n## {now} - [Phase 5] Design Studio 工程外壳创建\n"
            f"- 做了什么：使用 CST Python API 新建 Design Studio 工程并保存到 `cst_projects/design_studio/front_vent_protection_framework.cst`。\n"
            f"- 成功/失败：成功；Touchstone 输入块已存在于 `results/design_studio/enclosure_17port.s17p`。\n"
            f"- 输出文件路径：`cst_projects/design_studio/front_vent_protection_framework.cst`，`cst_projects/design_studio/front_vent_protection_framework_notes.md`\n"
            f"- 发现的问题：工程外壳已创建，但原理图元件自动放置和瞬态电路求解尚未完成。\n"
        )
    print(f"wrote={PROJECT}")
    print(f"wrote={NOTES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
