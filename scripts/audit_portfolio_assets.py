#!/usr/bin/env python3
"""检查作品集内容 JSON 中的素材路径、结构完整性和公开信息风险。"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


PHONE_RE = re.compile(r"\b1[3-9]\d{9}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
TOKEN_RE = re.compile(
    r"(sk-[A-Za-z0-9]{12,}|ghp_[A-Za-z0-9]{12,}|github_pat_[A-Za-z0-9_]+|"
    r"AKIA[0-9A-Z]{16}|BEGIN (?:RSA|OPENSSH|PRIVATE) KEY)",
)
LOCAL_PATH_RE = re.compile(r"(/Users/|/Desktop/|/private/|/var/|C:\\\\Users\\\\)")
PLACEHOLDER_WORDS = ("待确认", "placeholder", "sample", "example", "示例", "占位")


@dataclass
class Report:
    errors: list[str]
    warnings: list[str]
    info: list[str]

    def add_error(self, message: str) -> None:
        self.errors.append(message)

    def add_warning(self, message: str) -> None:
        self.warnings.append(message)

    def add_info(self, message: str) -> None:
        self.info.append(message)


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


def is_placeholder(value: str) -> bool:
    lowered = value.lower()
    return any(word.lower() in lowered for word in PLACEHOLDER_WORDS)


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
    report: Report,
    *,
    required: bool = True,
) -> None:
    if not isinstance(asset_path, str) or not asset_path.strip():
        if required:
            report.add_warning(f"{label} 为空。")
        return

    value = asset_path.strip()
    check_string_risks(label, value, report)

    resolved = normalize_asset(project_root, value)
    if resolved is None:
        return

    if not resolved.exists():
        message = f"{label} -> {value}，实际路径不存在：{resolved}"
        if required:
            report.add_error(f"缺失素材：{message}")
        else:
            report.add_warning(f"可选素材未找到：{message}")


def check_string_risks(label: str, value: Any, report: Report) -> None:
    if not isinstance(value, str):
        return

    text = value.strip()
    if not text:
        return

    if TOKEN_RE.search(text):
        report.add_error(f"{label} 疑似包含密钥或令牌。")

    if LOCAL_PATH_RE.search(text):
        report.add_error(f"{label} 疑似包含本机路径：{text}")

    if EMAIL_RE.search(text) and not is_placeholder(text):
        report.add_warning(f"{label} 包含邮箱，发布前确认是否可公开：{text}")

    if PHONE_RE.search(text):
        report.add_warning(f"{label} 包含疑似手机号，发布前确认是否可公开：{text}")

    if "待确认" in text:
        report.add_warning(f"{label} 仍为待确认内容。")


def walk_strings(prefix: str, value: Any, report: Report) -> None:
    if isinstance(value, str):
        check_string_risks(prefix, value, report)
        return

    if isinstance(value, list):
        for index, item in enumerate(value):
            walk_strings(f"{prefix}[{index}]", item, report)
        return

    if isinstance(value, dict):
        for key, item in value.items():
            walk_strings(f"{prefix}.{key}", item, report)


def check_profile(project_root: Path, data: dict[str, Any], report: Report) -> None:
    profile = data.get("profile")
    if not isinstance(profile, dict):
        report.add_error("profile 缺失或格式不正确。")
        return

    for required_field in ("name", "title"):
        if not str(profile.get(required_field, "")).strip():
            report.add_warning(f"profile.{required_field} 为空。")

    contact = profile.get("contact", {})
    if isinstance(contact, dict):
        for key in ("tel", "email", "wechat"):
            value = contact.get(key)
            if not isinstance(value, str) or not value.strip():
                report.add_warning(f"profile.contact.{key} 为空。")
            else:
                check_string_risks(f"profile.contact.{key}", value, report)
    else:
        report.add_warning("profile.contact 缺失或格式不正确。")

    privacy = data.get("privacy", {})
    contact_approved = isinstance(privacy, dict) and privacy.get("contactApproved") is True
    if not contact_approved:
        report.add_warning("privacy.contactApproved 不是 true，联系方式发布前仍需确认。")

    resume = profile.get("resume", {})
    if isinstance(resume, dict):
        resume_public = resume.get("public") is True
        check_asset(
            project_root,
            "profile.resume.path",
            resume.get("path"),
            report,
            required=resume_public,
        )
        if resume_public:
            report.add_warning("简历下载已标记为公开，发布前必须再次确认。")

    portrait = profile.get("portrait", {})
    if isinstance(portrait, dict):
        check_asset(
            project_root,
            "profile.portrait.path",
            portrait.get("path"),
            report,
            required=portrait.get("approved") is True,
        )

    qr = profile.get("qr", {})
    if isinstance(qr, dict):
        qr_approved = qr.get("approved") is True
        check_asset(project_root, "profile.qr.path", qr.get("path"), report, required=qr_approved)
        if qr_approved:
            report.add_warning("二维码已标记为确认使用，发布前仍需再次确认。")


def check_project_image_sets(data: dict[str, Any], report: Report) -> None:
    image_sets = data.get("projectImageSets", [])
    if image_sets is None:
        return

    if not isinstance(image_sets, list):
        report.add_warning("projectImageSets 格式不正确，应为数组。")
        return

    for index, image_set in enumerate(image_sets, start=1):
        if not isinstance(image_set, dict):
            report.add_warning(f"projectImageSets[{index}] 不是对象。")
            continue

        slug = image_set.get("projectSlug", f"第 {index} 组图片")
        start = image_set.get("start")
        end = image_set.get("end")
        missing = image_set.get("missing", [])

        if isinstance(start, int) and isinstance(end, int) and end < start:
            report.add_error(f"{slug} 的图片编号范围不正确：end 小于 start。")

        if not isinstance(missing, list):
            report.add_warning(f"{slug} 的 missing 应为数组，用来记录缺失编号。")

        for key in ("directory", "prefix", "notes"):
            check_string_risks(f"projectImageSets[{index}].{key}", image_set.get(key), report)


def check_projects(project_root: Path, data: dict[str, Any], report: Report) -> None:
    projects = data.get("projects")
    if not isinstance(projects, list) or not projects:
        report.add_error("projects 为空或格式不正确。")
        return

    seen_slugs: set[str] = set()
    for index, project in enumerate(projects, start=1):
        if not isinstance(project, dict):
            report.add_error(f"projects[{index}] 必须是对象。")
            continue

        title = str(project.get("title") or f"第 {index} 个项目")
        slug = project.get("slug")
        if not isinstance(slug, str) or not slug.strip():
            report.add_error(f"{title} 缺少 slug。")
        elif slug in seen_slugs:
            report.add_error(f"slug 重复：{slug}")
        else:
            seen_slugs.add(slug)

        for field in ("title", "englishTitle", "summary", "detailIntro", "year"):
            value = project.get(field)
            if field in ("title", "summary", "detailIntro") and not str(value or "").strip():
                report.add_warning(f"{title}.{field} 为空。")
            check_string_risks(f"{title}.{field}", value, report)

        for field in ("cardCover", "heroImage"):
            check_asset(project_root, f"{title}.{field}", project.get(field), report, required=True)

        for field in ("cover", "featuredCover"):
            check_asset(project_root, f"{title}.{field}", project.get(field), report, required=False)

        gallery = project.get("gallery")
        if not isinstance(gallery, list) or not gallery:
            report.add_error(f"{title} 的 gallery 为空或格式不正确。")
        else:
            unique_gallery = set()
            for image_index, image_path in enumerate(gallery, start=1):
                if isinstance(image_path, str):
                    if image_path in unique_gallery:
                        report.add_warning(f"{title}.gallery[{image_index}] 与前面的图片重复。")
                    unique_gallery.add(image_path)
                check_asset(project_root, f"{title}.gallery[{image_index}]", image_path, report)

        sections = project.get("sections")
        if not isinstance(sections, list) or len(sections) < 3:
            report.add_warning(f"{title} 的 sections 太少，建议至少包含概览、挑战、策略等模块。")


def print_report(report: Report) -> int:
    print("作品集发布前检查报告")
    print("=" * 24)

    if report.info:
        print("\n信息：")
        for item in report.info:
            print(f"- {item}")

    if report.warnings:
        print("\n提醒：")
        for item in report.warnings:
            print(f"- {item}")

    if report.errors:
        print("\n需要修复：")
        for item in report.errors:
            print(f"- {item}")
        print("\n结论：不建议发布，请先修复上面的问题。")
        return 1

    print("\n结论：未发现阻塞发布的问题。公开前仍需人工确认隐私和素材授权。")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        return usage()

    project_root = Path(argv[1]).expanduser().resolve()
    content_json = Path(argv[2]).expanduser().resolve()

    if not project_root.exists():
        print(f"错误：项目目录不存在：{project_root}")
        return 2

    data = load_json(content_json)
    report = Report(errors=[], warnings=[], info=[])
    report.add_info(f"项目目录：{project_root}")
    report.add_info(f"内容文件：{content_json}")

    walk_strings("content", data, report)
    check_profile(project_root, data, report)
    check_project_image_sets(data, report)
    check_projects(project_root, data, report)

    return print_report(report)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
