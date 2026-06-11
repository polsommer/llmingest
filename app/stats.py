from __future__ import annotations
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List

NUMERIC_DEFAULTS = {
    "distanceMoved": 0.0,
    "speed": 0.0,
    "acceleration": 0.0,
    "targetDistance": -1.0,
    "durationSeconds": 0.0,
    "playerHealthPct": 0.0,
    "playerActionPct": 0.0,
    "playerMindPct": 0.0,
}

STRING_DEFAULTS = {
    "goal": "unknown",
    "action": "unknown",
    "behavior": "unknown",
    "scene": "unknown",
    "routeCell": "",
    "targetKind": "none",
    "playerStateBucket": "unknown",
    "socialStateBucket": "unknown",
    "combatStateBucket": "unknown",
    "speedBucket": "unknown",
}

BOOL_DEFAULTS = {
    "success": False,
    "isInCombat": False,
    "isGrouped": False,
    "isMounted": False,
    "isSitting": False,
    "inWorldCell": False,
}

def normalize_record(record: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(record)
    for k, v in NUMERIC_DEFAULTS.items():
        if out.get(k) in ("", None):
            out[k] = v
        try:
            out[k] = float(out.get(k, v))
        except Exception:
            out[k] = v
    for k, v in STRING_DEFAULTS.items():
        if out.get(k) in ("", None):
            out[k] = v
        out[k] = str(out[k])
    for k, v in BOOL_DEFAULTS.items():
        if out.get(k) in ("", None):
            out[k] = v
        if isinstance(out[k], str):
            out[k] = out[k].lower() in ("true", "1", "yes")
    return out

def quality_and_rule(record: Dict[str, Any]) -> Dict[str, Any]:
    r = normalize_record(record)
    distance = float(r.get("distanceMoved", 0.0))
    speed = float(r.get("speed", 0.0))
    action = r.get("action", "unknown")
    behavior = r.get("behavior", "unknown")
    combat = bool(r.get("isInCombat", False))
    target_distance = float(r.get("targetDistance", -1.0))

    tags: List[str] = []
    rule = "observe"

    if distance < 0.15 and speed < 0.05 and action in ("move", "walk", "run", "forward"):
        tags.append("possible_stuck")
        rule = "unstick_reverse_turn_scan_open_space"
    elif distance < 0.15 and action == "stop":
        tags.append("human_pause")
        rule = "pause_then_scan_before_next_action"
    elif combat and target_distance > 0:
        tags.append("combat_context")
        rule = "face_target_keep_range_use_safe_ability"
    elif behavior == "human_pause":
        tags.append("natural_idle")
        rule = "keep_short_randomized_human_pause"
    elif distance > 0.5:
        tags.append("moving")
        rule = "continue_route_with_obstacle_scan"

    score = 1.0
    if "possible_stuck" in tags:
        score = 0.55
    elif "human_pause" in tags or "natural_idle" in tags:
        score = 0.85

    return {
        "ai_quality": {
            "score": score,
            "tags": tags,
            "reason": "Derived locally from movement/action/combat fields."
        },
        "ai_suggested_rule": rule,
        "ai_features": {
            "is_still": distance < 0.15 and speed < 0.05,
            "has_target": target_distance >= 0,
            "is_combat_sample": combat,
            "scene_route": f"{r.get('scene','unknown')}:{r.get('routeCell','')}",
        }
    }

def summarize(records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    actions = Counter()
    behaviors = Counter()
    scenes = Counter()
    routes = Counter()
    stuck_like = 0
    total = 0

    for rec in records:
        r = normalize_record(rec)
        total += 1
        actions[r["action"]] += 1
        behaviors[r["behavior"]] += 1
        scenes[r["scene"]] += 1
        routes[r["routeCell"]] += 1
        q = quality_and_rule(r)
        if "possible_stuck" in q["ai_quality"]["tags"]:
            stuck_like += 1

    return {
        "total_records": total,
        "actions": actions.most_common(20),
        "behaviors": behaviors.most_common(20),
        "scenes": scenes.most_common(20),
        "routes": routes.most_common(20),
        "stuck_like_records": stuck_like,
    }

def record_to_text(record: Dict[str, Any]) -> str:
    r = normalize_record(record)
    return (
        f"event={r.get('event')} source={r.get('source')} "
        f"goal={r.get('goal')} action={r.get('action')} behavior={r.get('behavior')} "
        f"scene={r.get('scene')} routeCell={r.get('routeCell')} "
        f"playerState={r.get('playerStateBucket')} social={r.get('socialStateBucket')} "
        f"combat={r.get('combatStateBucket')} isInCombat={r.get('isInCombat')} "
        f"targetKind={r.get('targetKind')} targetDistance={r.get('targetDistance')} "
        f"speedBucket={r.get('speedBucket')} distanceMoved={r.get('distanceMoved')} "
        f"speed={r.get('speed')} acceleration={r.get('acceleration')} "
        f"durationSeconds={r.get('durationSeconds')} "
        f"heading={r.get('heading')} x={r.get('x')} y={r.get('y')} z={r.get('z')}"
    )
