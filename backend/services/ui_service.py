"""Serves the BriefReady frontend: analysis in its shape, and saving to SQLite."""
import hashlib
import re
import time

from schemas import AppError
from services import ai_service
from services.database.db_connection import db

VAGUE = ["as soon as possible", "user friendly", "user-friendly", "asap", "modern", "simple", "nice",
         "good", "fast", "quick", "soon", "clean", "professional", "attractive", "beautiful", "easy",
         "better", "some", "etc", "cheap", "affordable", "premium", "scalable", "secure",
         "seamless", "intuitive", "robust"]


def _unique(items):
    return list(dict.fromkeys(i for i in items if i))


def _versions(table, project_id):
    return sorted(db.find(table, project_id=project_id), key=lambda r: r["version"])


def save_project(ui):
    """Mirror one frontend project into the database."""
    if not isinstance(ui, dict) or not all(isinstance(ui.get(k), str) and ui[k].strip()
                                           for k in ("id", "name")):
        raise AppError("Project needs 'id' and 'name'")
    with db.lock:
        old = db.get("projects", ui["id"]) or {}
        record = {**old, "id": ui["id"], "name": ui["name"],
                  "description": ui.get("request") or "", "json_data": ui}
        db.save("projects", record)

        known = {c["information"] for c in db.find("changes", project_id=ui["id"])}
        for text in ui.get("extras") or []:
            if text not in known:
                db.insert("changes", {"project_id": ui["id"], "information": text})

        # Keep manual edits of the brief: one 'manual_edit' version, updated in place
        brief = ui.get("brief")
        if brief and ui.get("briefEdited"):
            content = {"title": ui["name"],
                       "sections": [{"heading": "Project brief", "content": brief}]}
            briefs = _versions("briefs", ui["id"])
            if briefs and briefs[-1]["source"] == "manual_edit":
                db.update("briefs", briefs[-1]["id"], {"content": content})
            else:
                db.insert("briefs", {"project_id": ui["id"], "content": content,
                                     "source": "manual_edit", "version": len(briefs) + 1})
    return record


def delete_project(project_id):
    db.delete("projects", project_id)


def analyze(ui):
    record = save_project(ui)
    request_text = record["description"]
    if not request_text.strip():
        raise AppError("The client request is empty")

    extras = ui.get("extras") or []
    answers = [{"question": a.get("question", ""), "answer": a["text"]}
               for a in (ui.get("answers") or {}).values() if a.get("text", "").strip()]
    context = {"project": record, "answers": answers,
               "changes": [{"information": x} for x in extras],
               "latest_analysis": None, "all_edits": []}
    result = ai_service.analyze(context)

    with db.lock:
        analysis = db.insert("analyses", {"project_id": ui["id"], "result": result, "edits": {},
                                          "version": len(_versions("analyses", ui["id"])) + 1})

    warning = None
    ai_brief = None
    try:
        content = ai_service.generate_brief({**context, "latest_analysis": analysis})
        ai_brief = "\n\n".join(s["content"] for s in content["sections"])
        with db.lock:
            db.insert("briefs", {"project_id": ui["id"], "content": content, "source": "ai",
                                 "version": len(_versions("briefs", ui["id"])) + 1})
    except AppError as error:
        warning = f"Analysis is ready, but the AI brief failed: {error.message}"

    return {"analysis": _for_frontend(result, [request_text, *extras], ai_brief), "warning": warning}


def _for_frontend(result, given, ai_brief):
    text = "\n".join(given)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+|;", text) if s.strip()]
    by_status = {status: _unique(r["text"] for r in result["requirements"] if r["status"] == status)
                 for status in ("Confirmed", "Unclear", "Missing")}
    questions = {}
    for q in result["questions"]:
        key = "ai:" + hashlib.sha1(q["text"].lower().encode()).hexdigest()[:12]
        questions[key] = {"id": key, "priority": q["priority"], "text": q["text"]}

    deliverables = {}
    for item in result["deliverables"]:
        name = item if isinstance(item, str) else item["text"]
        group = "Quality" if isinstance(item, dict) and item.get("category") == "Non-Functional" else "Development"
        deliverables[f"{group}:{name}"] = (group, name)
    for name in _unique(result["to_be_confirmed"]):
        deliverables[f"To be confirmed:{name}"] = ("To be confirmed", name)

    return {
        "confirmed": by_status["Confirmed"],
        "unclear": by_status["Unclear"],
        "missing": by_status["Missing"],
        "vague": [w for w in VAGUE if re.search(rf"\b{w}\b", text, re.I)],
        "dependencies": _unique(f"{d['from']} depends on {d['to']}: {d['explanation']}"
                                for d in result["dependencies"]),
        "conflicts": _unique(c if isinstance(c, str) else c.get("explanation") for c in result["conflicts"]),
        "decisions": _unique(s for s in sentences if re.search(
            r"\b(or|maybe|might|not sure|tbd|later|decide|possibly|perhaps)\b|\?", s, re.I)),
        "questions": list(questions.values()),
        "deliverables": [{"key": k, "group": g, "text": t} for k, (g, t) in deliverables.items()],
        "analysedAt": int(time.time() * 1000),
        "aiBrief": ai_brief,
    }
