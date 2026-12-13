"""Validation and public projections for composed Demiurge lessons."""
import ast
import copy
from datetime import datetime
import math
import hashlib
import json
import re

from course_contract import _validate_skill_route, course_content_fingerprint, nonempty, slug

LESSON_SCHEMA_VERSION = 2
BLOCK_TYPES = {
    "explanation", "bullets", "equation", "code", "voice-animation", "animation",
    "diagram", "interactive-graph", "simulation", "source", "khan-video", "exercise", "feedback", "artifact",
}
RESPONSE_TYPES = {"multiple-choice", "short-text", "long-text", "numeric", "code-text"}
EVALUATION_MODES = {"manual", "choice", "numeric"}
PUBLIC_BLOCK_FIELDS = {"id", "type", "concepts", "purpose", "text", "items", "equation", "code",
                       "artifact_id", "source_id", "exercise_id", "options", "caption", "label",
                       "representation_id", "clip_start_seconds", "clip_end_seconds", "claim"}
REPRESENTATION_BLOCK_TYPES = {
    "manim": {"voice-animation", "animation"},
    "image": {"diagram", "artifact"},
    "diagram": {"diagram", "artifact"},
    "simulation": {"interactive-graph", "simulation"},
    "pdf": {"artifact"},
    "text": {"explanation", "bullets", "equation", "code", "source", "feedback"},
    "exercise": {"exercise"},
    "khan": {"khan-video"},
}
TEACHING_FORMS = {
    "explanation": "prose", "bullets": "prose", "equation": "notation",
    "code": "code", "source": "source", "khan-video": "video", "diagram": "still visual",
    "voice-animation": "motion", "animation": "motion",
    "interactive-graph": "interactive model", "simulation": "interactive model",
    "artifact": "artifact",
}


def _finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError, OverflowError):
        return False


def _strings(value, label, required=False):
    if not isinstance(value, list) or (required and not value):
        raise ValueError(f"{label} must be a {'nonempty ' if required else ''}list")
    if any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{label} must contain nonempty text")
    return value


def _timestamp(value, label):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError(f"{label} must be an ISO UTC timestamp")
    try:
        datetime.fromisoformat(value[:-1])
    except ValueError as exc:
        raise ValueError(f"{label} must be a real ISO UTC timestamp") from exc


def _validate_design_receipt(receipt, course, created_at, updated_at, lesson,
                             require_content_binding=False):
    if not isinstance(receipt, dict):
        raise ValueError("ready lesson requires design_receipt from skills/lesson-design/SKILL.md")
    _timestamp(receipt.get("designed_at"), "design_receipt.designed_at")
    if (datetime.fromisoformat(receipt["designed_at"][:-1])
            < datetime.fromisoformat(created_at[:-1])):
        raise ValueError("design_receipt.designed_at must not be earlier than created_at")
    if (datetime.fromisoformat(receipt["designed_at"][:-1])
            > datetime.fromisoformat(updated_at[:-1])):
        raise ValueError("design_receipt.designed_at must not be later than updated_at")
    fingerprint = receipt.get("course_fingerprint")
    if not isinstance(fingerprint, str) or not re.fullmatch(r"[0-9a-f]{64}", fingerprint):
        raise ValueError("design_receipt.course_fingerprint must be a sha256 hex fingerprint")
    if fingerprint != course_content_fingerprint(course):
        raise ValueError("design_receipt.course_fingerprint must match the enrolled course content fingerprint")
    route = receipt.get("skill_route")
    if route != "skills/lesson-design/SKILL.md":
        raise ValueError("design_receipt.skill_route must be skills/lesson-design/SKILL.md")
    _validate_skill_route(route)
    if receipt.get("review") != "pass":
        raise ValueError("design_receipt.review must be pass after the lesson-design review checklist")
    version = receipt.get("schema_version", 1)
    if isinstance(version, bool) or version not in (1, 2):
        raise ValueError("design_receipt.schema_version must be 1 or 2")
    if require_content_binding and version != 2:
        raise ValueError("new ready publication requires a content-bound design_receipt schema_version 2")
    if version == 2 or "lesson_content_fingerprint" in receipt:
        if receipt.get("lesson_content_fingerprint") != lesson_design_fingerprint(lesson):
            raise ValueError("design_receipt.lesson_content_fingerprint must match the reviewed lesson content")


_CLAIM_FUNCTIONS = {'abs': abs, 'sin': math.sin, 'cos': math.cos, 'sqrt': math.sqrt,
                    'exp': math.exp, 'log': math.log, 'tan': math.tan}
_CLAIM_NODES = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Call,
                ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod,
                ast.USub, ast.UAdd)


def _evaluate_claim(expression: str, variables: dict) -> float:
    tree = ast.parse(expression, mode='eval')
    for node in ast.walk(tree):
        if not isinstance(node, _CLAIM_NODES):
            raise ValueError('unsupported syntax')
        if isinstance(node, ast.Name) and node.id not in variables and node.id not in _CLAIM_FUNCTIONS:
            raise ValueError(f'unknown name {node.id}')
        if isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name)
                                               and node.func.id in _CLAIM_FUNCTIONS):
            raise ValueError('unsupported call')
    return float(eval(compile(tree, '<claim>', 'eval'), {'__builtins__': {}},
                      {**_CLAIM_FUNCTIONS, **variables}))


def _validate_claim(block_id: str, claim) -> None:
    """A visual claim is checked when the lesson is validated, not when it is read."""
    if not isinstance(claim, dict):
        raise ValueError(f'{block_id}.claim must be an object')
    expression = claim.get('expr')
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError(f'{block_id}.claim needs an expr')
    if 'expected' not in claim:
        raise ValueError(f'{block_id}.claim needs an expected value')
    at = claim.get('at', {})
    try:
        variables = {str(k): float(v) for k, v in at.items()} if isinstance(at, dict) else {'x': float(at)}
        expected = float(claim['expected'])
        tolerance = abs(float(claim.get('tolerance', 1e-6)))
        value = _evaluate_claim(expression, variables)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{block_id}.claim is not evaluable: {exc}') from exc
    if not math.isfinite(value) or abs(value - expected) > tolerance:
        raise ValueError(f'{block_id}.claim fails: {expression} = {value}, expected {expected}')


def _artifact_ids(data):
    artifacts = data.get("artifacts", [])
    if isinstance(artifacts, dict):
        return set(artifacts)
    if isinstance(artifacts, list):
        ids = set()
        for artifact in artifacts:
            if not isinstance(artifact, dict):
                raise ValueError("artifacts must contain objects")
            artifact_id = slug(artifact.get("id"))
            if artifact_id in ids:
                raise ValueError(f"Duplicate artifact ID: {artifact_id}")
            ids.add(artifact_id)
        return ids
    raise ValueError("artifacts must be a list or object")


def _validate_evaluation(evaluation, response_type, label):
    if not isinstance(evaluation, dict) or evaluation.get("mode") not in EVALUATION_MODES:
        raise ValueError(f"{label}.evaluation has an invalid mode")
    if "execute" in evaluation or any(evaluation.get(key) is True for key in ("executable", "code_execution", "run_code")):
        raise ValueError(f"{label}: executable submitted-code evaluation is forbidden")
    mode = evaluation["mode"]
    if response_type == "multiple-choice":
        if mode != "choice":
            raise ValueError(f"{label}: multiple-choice requires choice evaluation")
        options = evaluation.get("options")
        if (not isinstance(options, list) or not options or
                any(not isinstance(option, str) or not option.strip() for option in options) or
                len(options) != len(set(options))):
            raise ValueError(f"{label}: choice evaluation requires unique nonempty options")
        if "answer" not in evaluation or evaluation["answer"] not in options:
            raise ValueError(f"{label}: choice answer must be one of the options")
    elif response_type == "numeric" and mode != "numeric":
        raise ValueError(f"{label}: numeric requires numeric evaluation")
    elif response_type != "multiple-choice" and mode == "choice":
        raise ValueError(f"{label}: choice evaluation requires multiple-choice")
    if mode == "numeric":
        answer = evaluation.get("answer")
        tolerance = evaluation.get("tolerance")
        if not _finite_number(answer):
            raise ValueError(f"{label}: numeric answer must be numeric")
        if not _finite_number(tolerance) or tolerance < 0:
            raise ValueError(f"{label}: numeric tolerance must be nonnegative numeric")
    if mode == "manual" and any(key in evaluation for key in ("answer", "accepted", "tolerance", "solution")):
        raise ValueError(f"{label}: manual evaluation cannot include private answer fields")


def _validate_production(production, lesson_routes, label, *, require_dependencies):
    if not isinstance(production, dict):
        raise ValueError(f"{label}.production must be an object")
    route = production.get("skill_route")
    if route not in lesson_routes:
        raise ValueError(f"{label}.production.skill_route must be declared by the lesson")
    nonempty(production.get("brief"), f"{label}.production.brief")
    for field in ("must_include", "continuity", "acceptance_checks"):
        _strings(production.get(field), f"{label}.production.{field}", required=True)
    if require_dependencies and "depends_on_block_ids" not in production:
        raise ValueError(f"{label}.production.depends_on_block_ids is required; use [] when there are no dependencies")
    dependencies = production.get("depends_on_block_ids", [])
    _strings(dependencies, f"{label}.production.depends_on_block_ids")
    if require_dependencies and len(dependencies) != len(set(dependencies)):
        raise ValueError(f"{label}.production.depends_on_block_ids must be unique")
    return dependencies


def _lesson_prose(data):
    """Every learner-visible string, used to check that a glossary term is used."""
    parts = [data.get("title", ""), data.get("purpose", "")]
    for block in data.get("blocks", []):
        if not isinstance(block, dict):
            continue
        for field in ("text", "caption", "label", "equation", "code"):
            value = block.get(field)
            if isinstance(value, str):
                parts.append(value)
        items = block.get("items")
        if isinstance(items, list):
            parts.extend(item for item in items if isinstance(item, str))
    return "\n".join(parts)


def _validate_glossary(glossary, prose, lesson_concepts, publication):
    """The lesson's keyword list: real terms, used in the lesson, defined once."""
    if glossary is None:
        glossary = []
    if not isinstance(glossary, list):
        raise ValueError("glossary must be a list")
    seen = set()
    haystack = prose.casefold()
    for entry in glossary:
        if not isinstance(entry, dict):
            raise ValueError("each glossary entry must be an object")
        term = entry.get("term")
        definition = entry.get("definition")
        if not isinstance(term, str) or not term.strip():
            raise ValueError("glossary entries need a nonempty term")
        if len(term) > 80:
            raise ValueError(f"glossary term is too long: {term[:40]!r}")
        if term.strip().casefold() in seen:
            raise ValueError(f"duplicate glossary term: {term!r}")
        seen.add(term.strip().casefold())
        if not isinstance(definition, str) or not definition.strip():
            raise ValueError(f"glossary term {term!r} needs a definition")
        if len(definition) > 600:
            raise ValueError(f"glossary definition is too long for {term!r}")
        if term.strip().casefold() not in haystack:
            raise ValueError(f"glossary term {term!r} does not appear in the lesson")
        concepts = entry.get("concepts")
        if concepts is not None:
            _strings(concepts, f"glossary {term}.concepts")
            if any(concept not in lesson_concepts for concept in concepts):
                raise ValueError(f"glossary {term}.concepts must belong to the lesson")
    if publication == "ready" and len(glossary) < 3:
        raise ValueError("a ready lesson needs a glossary of at least three identified keywords")


def validate_lesson(data, course, *, require_content_binding=False):
    """Validate a lesson against an already validated version-two course."""
    if not isinstance(data, dict) or data.get("schema_version") not in (1, LESSON_SCHEMA_VERSION):
        raise ValueError("Lesson requires schema_version 1 or 2")
    requires_production = data["schema_version"] >= 2
    for key in ("id", "course_id", "chapter_id", "topic_id"):
        slug(data.get(key))
    for key in ("title", "purpose"):
        nonempty(data.get(key), key)
    if "teacher" not in data:
        raise ValueError("teacher must be present")
    if data["course_id"] != course.get("id"):
        raise ValueError("lesson.course_id must refer to the selected course")
    chapters = {chapter["id"]: chapter for chapter in course.get("chapters", [])}
    chapter = chapters.get(data["chapter_id"])
    if not chapter:
        raise ValueError("lesson.chapter_id must refer to a course chapter")
    topics = {topic["id"]: topic for topic in chapter.get("topics", [])}
    topic = topics.get(data["topic_id"])
    if not topic:
        raise ValueError("lesson.topic_id must belong to lesson.chapter_id")
    if data["teacher"] != topic["teacher"]:
        raise ValueError("lesson.teacher must match the topic teacher")
    lesson_concepts = _strings(data.get("concepts"), "concepts", required=True)
    if any(concept not in topic["concepts"] for concept in lesson_concepts):
        raise ValueError("lesson concepts must belong to the selected topic")
    routes = _strings(data.get("skill_routes"), "skill_routes", required=True)
    if len(routes) != len(set(routes)):
        raise ValueError("skill_routes must be unique")
    for route in routes:
        _validate_skill_route(route)
    _strings(data.get("assumptions"), "assumptions")
    if data.get("publication") not in {"draft", "ready", "archived"}:
        raise ValueError("publication must be draft, ready, or archived")
    _timestamp(data.get("created_at"), "created_at")
    _timestamp(data.get("updated_at"), "updated_at")
    if datetime.fromisoformat(data["updated_at"][:-1]) < datetime.fromisoformat(data["created_at"][:-1]):
        raise ValueError("updated_at must be greater than or equal to created_at")
    if data.get("publication") == "ready":
        _validate_design_receipt(
            data.get("design_receipt"), course, data["created_at"], data["updated_at"], data,
            require_content_binding=require_content_binding)
    elif "design_receipt" in data and data["design_receipt"] is not None:
        _validate_design_receipt(
            data.get("design_receipt"), course, data["created_at"], data["updated_at"], data)

    exercises = data.get("exercises")
    if not isinstance(exercises, list):
        raise ValueError("exercises must be a list")
    exercise_ids = set()
    for exercise in exercises:
        if not isinstance(exercise, dict):
            raise ValueError("each exercise must be an object")
        exercise_id = slug(exercise.get("id"))
        if exercise_id in exercise_ids:
            raise ValueError(f"Duplicate exercise ID: {exercise_id}")
        exercise_ids.add(exercise_id)
        concepts = _strings(exercise.get("concepts"), f"{exercise_id}.concepts", required=True)
        if any(c not in lesson_concepts for c in concepts):
            raise ValueError(f"{exercise_id}: concepts must belong to the lesson")
        nonempty(exercise.get("prompt"), f"{exercise_id}.prompt")
        response_type = exercise.get("response_type")
        if response_type not in RESPONSE_TYPES:
            raise ValueError(f"{exercise_id}: invalid response_type")
        _validate_evaluation(exercise.get("evaluation"), response_type, exercise_id)
        if "solution" in exercise:
            nonempty(exercise["solution"], f"{exercise_id}.solution")
        _strings(exercise.get("success_criteria"), f"{exercise_id}.success_criteria", required=True)
        refs = exercise.get("reference_block_ids", [])
        _strings(refs, f"{exercise_id}.reference_block_ids")
    topic_exercise_ids = set(topic.get("exercise_ids", []))
    for exercise_id in exercise_ids:
        if exercise_id not in topic_exercise_ids:
            raise ValueError(f"{exercise_id}: exercise must be listed in topic exercise_ids")

    blocks = data.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        raise ValueError("blocks must be a nonempty list")
    block_ids = set()
    artifact_ids = _artifact_ids(data)
    source_ids = set(course.get("sources", {}))
    representations = {item["id"]: item for item in topic.get("representations", [])}
    media_types = {"voice-animation", "animation", "diagram", "interactive-graph", "simulation", "artifact"}
    for block in blocks:
        if not isinstance(block, dict):
            raise ValueError("each block must be an object")
        block_id = slug(block.get("id"))
        if block_id in block_ids or block_id in exercise_ids:
            raise ValueError(f"Duplicate lesson ID: {block_id}")
        block_ids.add(block_id)
        block_type = block.get("type")
        if block_type not in BLOCK_TYPES:
            raise ValueError(f"{block_id}: invalid block type")
        if block.get("claim") is not None:
            _validate_claim(block_id, block["claim"])
        concepts = _strings(block.get("concepts"), f"{block_id}.concepts", required=True)
        if any(c not in lesson_concepts for c in concepts):
            raise ValueError(f"{block_id}: concepts must belong to the lesson")
        nonempty(block.get("purpose"), f"{block_id}.purpose")
        representation_id = block.get("representation_id")
        representation = None
        if representations and representation_id is not None:
            slug(representation_id)
            representation = representations.get(representation_id)
            if representation is None:
                raise ValueError(f"{block_id}: unknown representation {representation_id!r}")
            allowed_types = REPRESENTATION_BLOCK_TYPES[representation["kind"]]
            if block_type not in allowed_types:
                raise ValueError(
                    f"{block_id}: representation {representation_id!r} does not allow block type {block_type!r}")
            representation_concept = representation.get("concept")
            if representation_concept is not None and representation_concept not in concepts:
                raise ValueError(f"{block_id}: concepts must include the representation concept")
            if block["purpose"] != representation["purpose"]:
                raise ValueError(f"{block_id}: purpose must match the course representation")
        elif representation_id is not None:
            raise ValueError(f"{block_id}: representation_id requires a topic representation plan")
        if "production" not in block and requires_production:
            raise ValueError(f"{block_id}.production is required so every block has an assigned producer")
        if "production" in block:
            dependencies = _validate_production(
                block["production"], routes, block_id, require_dependencies=requires_production)
            if (representation is not None and representation.get("skill_route") is not None
                    and block["production"]["skill_route"] != representation["skill_route"]):
                raise ValueError(f"{block_id}.production.skill_route must match the course representation")
            if any(dependency not in block_ids - {block_id} for dependency in dependencies):
                raise ValueError(f"{block_id}.production.depends_on_block_ids must name earlier lesson blocks")
        if block_type == "exercise":
            if block.get("exercise_id") not in exercise_ids:
                raise ValueError(f"{block_id}: unknown exercise reference")
        if "exercise_id" in block and block["exercise_id"] not in exercise_ids:
            raise ValueError(f"{block_id}: unknown exercise reference")
        if "artifact_id" in block:
            if not isinstance(block["artifact_id"], str) or block["artifact_id"] not in artifact_ids:
                raise ValueError(f"{block_id}: unknown artifact reference")
        if block_type in media_types and block.get("artifact_id") not in artifact_ids:
            raise ValueError(f"{block_id}: media block requires a known artifact reference")
        if block_type in ("source", "khan-video"):
            if block.get("source_id") not in source_ids:
                raise ValueError(f"{block_id}: unknown source reference")
            if block_type == "khan-video":
                if block["source_id"] not in topic["resource_ids"]:
                    raise ValueError(f"{block_id}: Khan video source must belong to the current topic")
                if course["sources"][block["source_id"]].get("type") != "khan-video":
                    raise ValueError(f"{block_id}: Khan video source must have type khan-video")
                if not isinstance(block.get("text"), str) or not block["text"].strip():
                    raise ValueError(f"{block_id}: Khan video block needs a watch prompt in text")
                if ("production" in block and
                        block["production"]["skill_route"] != "skills/khan-academy/SKILL.md"):
                    raise ValueError(f"{block_id}: Khan video production must use the Khan Academy skill")
            has_clip = "clip_start_seconds" in block or "clip_end_seconds" in block
            if has_clip:
                source = course["sources"][block["source_id"]]
                start = block.get("clip_start_seconds")
                end = block.get("clip_end_seconds")
                if (source.get("type") != "khan-video" or type(start) is not int or
                        type(end) is not int or start < 0 or end <= start):
                    raise ValueError(f"{block_id}: Khan video clip requires integer start and end seconds")
        elif "source_id" in block and not isinstance(block["source_id"], str):
            raise ValueError(f"{block_id}: source_id must be text")
        elif "clip_start_seconds" in block or "clip_end_seconds" in block:
            raise ValueError(f"{block_id}: clip bounds require a source or Khan video block")
    for exercise in exercises:
        if any(ref not in block_ids for ref in exercise.get("reference_block_ids", [])):
            raise ValueError(f"{exercise['id']}: unknown reference block")
    if data["publication"] == "ready" and requires_production:
        forms = {TEACHING_FORMS[block["type"]] for block in blocks
                 if block["type"] in TEACHING_FORMS}
        if len(forms) < 2:
            raise ValueError("ready lesson needs at least two distinct teaching forms; "
                             "exercise and feedback blocks do not count")
    _validate_glossary(data.get("glossary"), _lesson_prose(data), lesson_concepts,
                       data["publication"])
    _validate_slides(data.get("slides"), block_ids)
    return data


def _validate_slides(slides, block_ids):
    """Optional authored slides: one idea each, a few short points, no paragraphs."""
    if slides is None:
        return
    if not isinstance(slides, list) or not slides:
        raise ValueError("slides must be a nonempty list when present")
    seen = set()
    for slide in slides:
        if not isinstance(slide, dict):
            raise ValueError("each slide must be an object")
        slide_id = slug(slide.get("id"))
        if slide_id in seen:
            raise ValueError(f"duplicate slide id: {slide_id}")
        seen.add(slide_id)
        nonempty(slide.get("title"), f"{slide_id}.title")
        points = slide.get("points", [])
        if (not isinstance(points, list) or len(points) > 6
                or any(not isinstance(p, str) or not p.strip() for p in points)):
            raise ValueError(f"{slide_id}.points must be at most six nonempty strings")
        if any(len(p) > 300 for p in points):
            raise ValueError(f"{slide_id}: a slide point is a line, not a paragraph (300 characters at most)")
        for field in ("equation", "code", "caption"):
            if field in slide and not isinstance(slide[field], str):
                raise ValueError(f"{slide_id}.{field} must be text")
        if not points and not slide.get("equation") and not slide.get("code"):
            raise ValueError(f"{slide_id} needs points, an equation, or code")
        refs = slide.get("block_ids", [])
        if not isinstance(refs, list) or any(ref not in block_ids for ref in refs):
            raise ValueError(f"{slide_id}.block_ids must name lesson blocks")


def public_block(block):
    return {key: copy.deepcopy(block[key]) for key in PUBLIC_BLOCK_FIELDS if key in block}


def exercise_fingerprint(exercise):
    payload = json.dumps(exercise, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def task_fingerprint(exercise):
    # Editorial criteria/solution changes do not make the same question fresh.
    fields = {key: exercise[key] for key in ('prompt', 'response_type')}
    if exercise['evaluation']['mode'] == 'choice':
        fields['options'] = exercise['evaluation']['options']
    return exercise_fingerprint(fields)


def public_exercise(exercise):
    evaluation = {"mode": exercise["evaluation"]["mode"]}
    if evaluation["mode"] == "choice":
        evaluation["options"] = copy.deepcopy(exercise["evaluation"]["options"])
    result = {"id": exercise["id"], "concepts": list(exercise["concepts"]), "prompt": exercise["prompt"],
              "response_type": exercise["response_type"], "evaluation": evaluation,
              "exercise_fingerprint": exercise_fingerprint(exercise)}
    if exercise.get("reference_block_ids"):
        result["reference_block_ids"] = list(exercise["reference_block_ids"])
    return result


def public_lesson(data):
    result = {"schema_version": data["schema_version"], "id": data["id"], "course_id": data["course_id"],
            "chapter_id": data["chapter_id"], "topic_id": data["topic_id"], "title": data["title"],
            "purpose": data["purpose"], "concepts": list(data["concepts"]), "teacher": data["teacher"],
            "blocks": [public_block(block) for block in data["blocks"]],
            "glossary": [{"term": entry["term"], "definition": entry["definition"]}
                         for entry in data.get("glossary") or []],
            "exercises": [public_exercise(exercise) for exercise in data["exercises"]],
            "publication": data["publication"], "updated_at": data["updated_at"]}
    if isinstance(data.get("slides"), list):
        result["slides"] = copy.deepcopy(data["slides"])
    for exercise in result['exercises']:
        exercise['lesson_fingerprint'] = lesson_fingerprint(data)
    if isinstance(data.get("design_receipt"), dict):
        public_fields = {"schema_version", "designed_at", "course_fingerprint", "skill_route",
                         "review", "lesson_content_fingerprint"}
        result["design_receipt"] = {key: copy.deepcopy(value)
                                    for key, value in data["design_receipt"].items()
                                    if key in public_fields}
    return result


def lesson_design_fingerprint(data):
    """Version-one authored-content hash; deliberately excludes its own receipt.

    Includes private briefs, criteria, answers and artifact references. It does
    not attest to mutable external media bytes or to the quality of a review.
    Keep lesson_fingerprint unchanged: attempt snapshots use the whole file.
    """
    content = {key: value for key, value in data.items()
               if key not in {"design_receipt", "publication", "created_at", "updated_at"}}
    payload = json.dumps({"fingerprint_version": 1, "content": content}, sort_keys=True,
                         separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def lesson_fingerprint(data):
    payload = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode()).hexdigest()
