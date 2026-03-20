from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import yaml
from pyvis.network import Network


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Expected mapping in {path}, got {type(data).__name__}")
    return data


def _parse_task_dependencies_from_crew_py(path: Path) -> dict[str, list[str]]:
    """
    Parse CrewAI task dependencies from crew.py.

    We look for methods decorated with @task that return Task(..., depends_on=[self.other_task, ...]).
    """
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    deps: dict[str, list[str]] = {}

    for node in tree.body:
        if not isinstance(node, ast.ClassDef):
            continue

        for fn in node.body:
            if not isinstance(fn, ast.FunctionDef):
                continue

            is_task = any(
                isinstance(dec, ast.Name) and dec.id == "task"
                for dec in fn.decorator_list
            )
            if not is_task:
                continue

            task_name = fn.name
            deps.setdefault(task_name, [])

            for stmt in fn.body:
                if not isinstance(stmt, ast.Return) or not isinstance(stmt.value, ast.Call):
                    continue
                if not (isinstance(stmt.value.func, ast.Name) and stmt.value.func.id == "Task"):
                    continue

                for kw in stmt.value.keywords:
                    if kw.arg != "depends_on":
                        continue
                    if not isinstance(kw.value, ast.List):
                        continue
                    for elt in kw.value.elts:
                        if isinstance(elt, ast.Attribute) and isinstance(elt.value, ast.Name) and elt.value.id == "self":
                            deps[task_name].append(elt.attr)

    return deps


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    src_root = repo_root / "src" / "crewai_website_gen"
    config_root = src_root / "config"

    agents_path = config_root / "agents.yaml"
    tasks_path = config_root / "tasks.yaml"
    crew_path = src_root / "crew.py"

    agents = _load_yaml(agents_path)
    tasks = _load_yaml(tasks_path)
    deps = _parse_task_dependencies_from_crew_py(crew_path)

    output_dir = repo_root / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    out_html = output_dir / "agent_map.html"

    net = Network(height="800px", width="100%", directed=True, bgcolor="#0b1220", font_color="#e5e7eb")
    net.barnes_hut()

    for agent_id, cfg in agents.items():
        role = (cfg or {}).get("role", "").strip()
        label = f"{agent_id}\n{role}" if role else agent_id
        net.add_node(
            f"agent:{agent_id}",
            label=label,
            shape="box",
            color="#2563eb",
            title=str((cfg or {}).get("goal", "")).strip(),
        )

    for task_id, cfg in tasks.items():
        agent = (cfg or {}).get("agent", "").strip()
        title = (cfg or {}).get("description", "")
        net.add_node(
            f"task:{task_id}",
            label=task_id,
            shape="ellipse",
            color="#10b981",
            title=str(title).strip(),
        )
        if agent:
            net.add_edge(f"agent:{agent}", f"task:{task_id}", arrows="to", color="#93c5fd")

    for task_id, depends_on in deps.items():
        for dep in depends_on:
            net.add_edge(f"task:{dep}", f"task:{task_id}", arrows="to", color="#f59e0b")

    net.set_options(
        """
        var options = {
          "physics": {
            "barnesHut": { "gravitationalConstant": -9000, "springLength": 180, "springConstant": 0.05 },
            "minVelocity": 0.75
          },
          "edges": {
            "smooth": { "type": "dynamic" }
          }
        }
        """
    )

    net.write_html(str(out_html), open_browser=False)
    print(f"Wrote {out_html}")


if __name__ == "__main__":
    main()

