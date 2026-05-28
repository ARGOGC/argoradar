"""Argo Radar — daily investor matching. Run: python run.py"""
import os, datetime, yaml
from dotenv import load_dotenv
from radar import projects, discovery_apollo, discovery_web, analyze, memory, digest

load_dotenv()


def main():
    cfg = yaml.safe_load(open(os.path.join(os.path.dirname(__file__), "config.yaml")))
    vault = os.environ["OBSIDIAN_VAULT"]
    date_str = datetime.date.today().isoformat()

    prio = projects.load_priority_projects(vault, cfg["max_projects"])
    if not prio:
        print("No priority projects found in <vault>/Projects/. Mark notes priority: true.")
        return
    print(f"Priority projects: {[p['title'] for p in prio]}")

    results = []
    for p in prio:
        brief = projects.project_brief(p)
        candidates = (discovery_apollo.search(p, cfg["apollo_candidates"])
                      + discovery_web.search(p, cfg["web_candidates"]))
        candidates = memory.filter_new(p["title"], candidates)
        print(f"  {p['title']}: {len(candidates)} new candidates")
        if not candidates:
            results.append((p["title"], []))
            continue
        # trim payload fed to the model
        lean = [{k: c[k] for k in ("name", "domain", "blurb", "location", "source")}
                for c in candidates]
        matches = analyze.analyze(cfg["rubric"], brief, lean, cfg["min_confidence"])
        matches = matches[: cfg["investors_per_project"]]
        results.append((p["title"], matches))
        memory.remember(p["title"], candidates)

    md = digest.build_markdown(results, date_str)
    path = digest.write_obsidian(vault, md, date_str)
    print(f"Wrote {path}")
    digest.send_email(md, date_str)


if __name__ == "__main__":
    main()
