#!/usr/bin/env python3
"""检查作品集内容 JSON 中的素材路径和公开信息风险。"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


RISK_WORDS = ("待确认", "手机号", "微信", "身份证", "银行卡", "password", "secret", "token")


def usage() -> int:
    print("用法：python3 scripts/audit_portfolio_assets.py <项目目录> <内容JSON>")
    return 2


def load_json(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"错误：找不到内容 JSON：{path}")
    except json.JSONDecodeError as exc:
        raise SystemExit(f"错误：内容 JSON 格式不正确：{path}，第 {exc.lineno} 行")

    if not isinstance(data, dict):
        raise SystemExit("错误：内容 JSON 顶层必须是对象。")
    return data


def is_external(path: str) -> bool:
    parsed = urlparse(path)
    return parsed.scheme in {"http", "https", "data"}


def normalize_asset(project_root: Path, asset_path: str) -> Path | None:
    if not asset_path or is_external(asset_path):
        return None

    clean_path = asset_path.split("?", 1)[0].split("#", 1)[0]
    if clean_path.startswith("/"):
        return project_root / "public" / clean_path.lstrip("/")
    return project_root / clean_path


def check_asset(
    project_root: Path,
    label: str,
    asset_path: Any,
    warnings: list[str],
    errors: list[str],
) -> None:
    if not isinstance(asset_path, str) or not asset_path.strip():
        warnings.append(f"提醒：{label} 为空。")
        return

    resolved = normalize_asset(project_root, asset_path.strip())
    if resolved is None:
        return

    if not resolved.exists():
        errors.append(f"缺图：{label} -> {asset_path}，实际路径不存在：{resolved}")


def check_text_risk(label: str, value: Any, warnings: list[str]) -> None:
    if not isinstance(value, str):
        return

    text = value.strip()
    if not text:
        warnings.append(f"提醒：{label} 为空。")
        return

    if any(word.lower() in text.lower() for word in RISK_WORDS):
        warnings.append(f"隐私提醒：{label} 包含需要确认的内容：{text}")


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        return usage()

    project_root = Path(argv[1]).expanduser().resolve()
    content_json = Path(argv[2]).expanduser().resolve()

    if not project_root.exists():
        print(f"错误：项目目录不存在：{project_root}")
        return 2

    data = load_json(content_json)
    warnings: list[str] = []
    errors: list[str] = []

    profile = data.get("profile", {})
    if not isinstance(profile, dict):
        errors.append("错误：profile 必须是对象。")
        profile = {}

    contact = profile.get("contact", {})
    if isinstance(contact, dict):
        for key in ("tel", "email", "wechat"):
            check_text_risk(f"profile.contact.{key}", contact.get(key), warnings)
    else:
        warnings.append("提醒：profile.contact 缺失或格式不正确。")

    resume = profile.get("resume", {})
    if isinstance(resume, dict):
        check_asset(project_root, "profile.resume.path", resume.get("path"), warnings, errors)
        if resume.get("public") is True:
            warnings.append("隐私提醒：简历下载已标记为公开，发布前必须让用户确认。")

    portrait = profile.get("portrait", {})
    if isinstance(portrait, dict):
        check_asset(project_root, "profile.portrait.path", portrait.get("path"), warnings, errors)

    qr = profile.get("qr", {})
    if isinstance(qr, dict):
        check_asset(project_root, "profile.qr.path", qr.get("path"), warnings, errors)
        if qr.get("approved") is True:
            warnings.append("隐私提醒：二维码已标记为确认使用，发布前仍需再次确认。")

    projects = data.get("projects", [])
    if not isinstance(projects, list) or not projects:
        warnings.append("提醒：projects 为空或格式不正确。")
        projects = []

    seen_slugs: set[str] = set()
    for index, project in enumerate(projects, start=1):
        if not isinstance(project, dict):
            errors.append(f"错误：projects[{index}] 必须是对象。")
            continue

        title = project.get("title") or f"第 {index} 个项目"
        slug = project.get("slug")
        if not isinstance(slug, str) or not slug.strip():
            warnings.append(f"提醒：{title} 缺少 slug。")
        elif slug in seen_slugs:
            errors.append(f"错误：slug 重复：{slug}")
        else:
            seen_slugs.add(slug)

        for field in ("title", "summary", "detailIntro"):
            check_text_risk(f"{title}.{field}", project.get(field), warnings)

        check_asset(project_root, f"{title}.cardCover", project.get("cardCover"), warnings, errors)
        check_asset(project_root, f"{title}.heroImage", project.get("heroImage"), warnings, errors)

        gallery = project.get("gallery", [])
        if not isinstance(gallery, list) or not gallery:
            warnings.append(f"提醒：{title} 的 gallery 为空或格式不正确。")
        else:
            for image_index, image_path in enumerate(gallery, start=1):
                check_asset(project_root, f"{title}.gallery[{image_index}]", image_path, warnings, errors)

    print("作品集素材检查完成。")
    if warnings:
        print("\n提醒：")
        for item in warnings:
            print(f"- {item}")

    if errors:
        print("\n需要修复：")
        for item in errors:
            print(f"- {item}")
        return 1

    print("\n未发现缺失素材。发布前仍需人工确认个人信息是否保留。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
