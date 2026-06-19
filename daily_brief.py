# -*- coding: utf-8 -*-
"""
daily_brief.py
==============

Daily-brief overlay (每日情报区) inspired by worldcup2026-prediction-skill.

Reads `daily_brief.json` next to this file and exposes helpers that mutate a
team's in-memory data right before scoring, so injuries / form / rank deltas
take effect without touching `football_data.py` or rebuilding the EXE.

Usage:
    from daily_brief import apply_to_team
    home_data = apply_to_team(home_data)
"""

from __future__ import annotations
import copy
import json
import os
from pathlib import Path
from typing import Optional


_BRIEF_PATH = Path(__file__).resolve().parent / "daily_brief.json"
_CACHE = {"mtime": 0.0, "data": None}


def _load() -> dict:
    try:
        st = _BRIEF_PATH.stat()
    except FileNotFoundError:
        _CACHE["mtime"] = 0
        _CACHE["data"] = {}
        return _CACHE["data"]
    if st.st_mtime != _CACHE["mtime"]:
        try:
            _CACHE["data"] = json.loads(_BRIEF_PATH.read_text(encoding="utf-8"))
        except Exception:
            _CACHE["data"] = {}
        _CACHE["mtime"] = st.st_mtime
    return _CACHE["data"] or {}


def get_team_brief(team_name: str) -> dict:
    """Return brief overlay for a team (by EN key, e.g. "Mexico")."""
    brief = _load()
    teams = brief.get("teams") or {}
    return teams.get(team_name) or {}


def get_match_brief(home: str, away: str) -> dict:
    brief = _load()
    matches = brief.get("matches") or {}
    return matches.get(f"{home} vs {away}") or matches.get(f"{away} vs {home}") or {}


def apply_to_team(team_data: dict) -> dict:
    """Return a shallow copy of team_data with daily-brief overrides applied."""
    if not team_data:
        return team_data
    name = team_data.get("name") or ""
    if not name:
        return team_data
    overlay = get_team_brief(name)
    if not overlay:
        return team_data
    out = dict(team_data)

    rank_delta = overlay.get("rank_delta")
    if isinstance(rank_delta, (int, float)) and rank_delta != 0:
        try:
            cur = int(out.get("rank", 50))
            out["rank"] = max(1, cur + int(rank_delta))
        except Exception:
            pass

    if overlay.get("form_override"):
        out["form"] = overlay["form_override"]

    injuries = overlay.get("injuries") or []
    if injuries:
        injury_text = "、".join(str(i) for i in injuries)
        out["injuries"] = injury_text
        kp = str(out.get("key_players", "") or "")
        out["key_players"] = (kp + (" | " if kp else "") + f"伤停: {injury_text}").strip()

    note = overlay.get("note")
    if note:
        out["brief_note"] = note
    return out


def get_brief_meta() -> dict:
    brief = _load()
    return {"updated": brief.get("updated"), "path": str(_BRIEF_PATH)}
