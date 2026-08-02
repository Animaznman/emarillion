from typing import Any, Dict

def die_size(die: str) -> int:
    return int(die[1:]) if isinstance(die, str) and die.startswith("d") else 0


def compute_character_secondary_stats(attributes: Dict[str, str], level: int = 5) -> Dict[str, Any]:
    """Compute initiative, hp/mp, defense and magic defense from attribute dice.

    attributes: mapping of attribute name to die string (e.g., 'd6')
    """
    initiative = die_size(attributes.get("Dexterity", "d6")) + die_size(attributes.get("Insight", "d6"))
    max_hp = level + 5 * die_size(attributes.get("Might", "d6"))
    max_mp = level + 5 * die_size(attributes.get("Willpower", "d6"))
    defense = die_size(attributes.get("Dexterity", "d6"))
    magic_defense = die_size(attributes.get("Insight", "d6"))
    accuracy_bonus = level // 10
    damage_bonus = 0
    if level >= 60:
        damage_bonus = 15
    elif level >= 40:
        damage_bonus = 10
    elif level >= 20:
        damage_bonus = 5

    return {
        "initiative": initiative,
        "max_hp": max_hp,
        "current_hp": max_hp,
        "max_mp": max_mp,
        "current_mp": max_mp,
        "defense": defense,
        "magic_defense": magic_defense,
        "accuracy_bonus": accuracy_bonus,
        "damage_bonus": damage_bonus,
    }


def normalize_actor_for_combat(record: Any, kind: str = "adversary") -> Dict[str, Any]:
    """Normalize a Character or Adversary ORM record or dict into a standard combat actor dict.

    record: ORM object or dict with fields similar to models.py
    kind: 'character' or 'adversary'
    """
    # Helper to read attribute safely
    def _get(obj, key, default=None):
        if isinstance(obj, dict):
            return obj.get(key, default)
        return getattr(obj, key, default)

    name = _get(record, "name", "Unknown")
    level = int(_get(record, "level", 5) or 5)
    stats = _get(record, "stats", {}) or {}
    # Character saves stats under 'statistics' while adversary uses 'secondary'
    if kind == "character":
        attributes = stats.get("attributes", {})
        statistics = stats.get("statistics", {})
        def_val = int(statistics.get("defense", 0))
        mdef_val = int(statistics.get("magic_defense", 0))
        current_hp = int(statistics.get("current_hp", statistics.get("max_hp", 0)))
        max_hp = int(statistics.get("max_hp", 0))
        current_mp = int(statistics.get("current_mp", statistics.get("max_mp", 0)))
        max_mp = int(statistics.get("max_mp", 0))
    else:
        attributes = stats.get("attributes", {})
        secondary = stats.get("secondary", {})
        def_val = int(secondary.get("defense", 0))
        mdef_val = int(secondary.get("magic_defense", 0))
        current_hp = int(secondary.get("current_hp", secondary.get("max_hp", 0)))
        max_hp = int(secondary.get("max_hp", 0))
        current_mp = int(secondary.get("current_mp", secondary.get("max_mp", 0)))
        max_mp = int(secondary.get("max_mp", 0))

    affinity = stats.get("affinity", {}) if isinstance(stats, dict) else {}

    return {
        "name": name,
        "kind": kind,
        "level": level,
        "attributes": attributes,
        "defense": def_val,
        "magic_defense": mdef_val,
        "current_hp": current_hp,
        "max_hp": max_hp,
        "current_mp": current_mp,
        "max_mp": max_mp,
        # IP (initiative points / action points) default to 0 unless provided by source
        "current_ip": int(stats.get("current_ip", 0)) if isinstance(stats, dict) else 0,
        "max_ip": int(stats.get("max_ip", 0)) if isinstance(stats, dict) else 0,
        "affinity": affinity,
        "raw": record,
    }
