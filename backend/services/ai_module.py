"""Runs the AI_Module folder and converts its output to the backend contract."""
import os
import re
import sys
from pathlib import Path

folder = Path(os.getenv("AI_MODULE_DIR") or Path(__file__).resolve().parents[2] / "AI_Module")


def run(task, context):
    if str(folder) not in sys.path:
        sys.path.append(str(folder))
    return _analyze(context) if task == "analyze" else _brief(context)


def _description(context):
    parts = [context["project"]["description"]]
    parts += [f"Additional information: {c['information']}" for c in context.get("changes", [])]
    parts += [f"Question: {a['question']} Answer: {a['answer']}" for a in context.get("answers", [])]
    return "\n".join(parts)


def _analyze(context):
    from ai.pipeline import analyze_project
    from ai.schemas.input_schema import ProjectInput

    ai = analyze_project(ProjectInput(project_name=context["project"]["name"],
                                      project_description=_description(context)))
    unclear = {a["requirement"] for a in ai["ambiguities"]}
    return {
        "requirements": [{"text": r["requirement"],
                          "status": "Unclear" if r["requirement"] in unclear else "Confirmed"}
                         for r in ai["requirements"]]
        + [{"text": name, "status": "Unclear"}
           for name in sorted(unclear - {r["requirement"] for r in ai["requirements"]})]
        + [{"text": a["missing_detail"], "status": "Missing"} for a in ai["ambiguities"]],
        "vague_expressions": [f"{a['requirement']}: {a['issue']}" for a in ai["ambiguities"]],
        "unresolved_decisions": [],
        "dependencies": [{"from": d["requirement"], "to": d["depends_on"],
                          "explanation": d["explanation"]} for d in ai["dependencies"]],
        "conflicts": [c["explanation"] for c in ai["contradictions"]],
        "questions": [{"text": q["question"], "priority": q["priority"]}
                      for q in ai["clarification_questions"]],
        "deliverables": [{"text": r["requirement"], "category": r["category"]}
                         for r in ai["requirements"]],
        "to_be_confirmed": [a["missing_detail"] for a in ai["ambiguities"]],
    }


def _brief(context):
    from ai.brief.brief_generator import generate_final_brief

    latest = context.get("latest_analysis") or {}
    text = generate_final_brief({
        "project_name": context["project"]["name"],
        "client_request": _description(context),
        "analysis": {**latest.get("result", {}), **latest.get("edits", {})},
    })
    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s*|\*\*", "", text).strip()
    return {"title": context["project"]["name"],
            "sections": [{"heading": "Project brief", "content": text}]}
