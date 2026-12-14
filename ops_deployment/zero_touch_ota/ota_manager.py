"""Simulasi pengelola Zero-Touch OTA berbasis slot immutable A/B dan rollback otomatis."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List


@dataclass
class SlotState:
    name: str
    release_id: str | None = None
    healthy: bool = True


@dataclass
class OtaState:
    active_slot: str = "slot_a"
    staged_slot: str = "slot_b"
    pending_trial: bool = False
    boot_failures: int = 0
    slots: Dict[str, SlotState] = field(
        default_factory=lambda: {
            "slot_a": SlotState(name="slot_a", release_id="baseline-0.0.1", healthy=True),
            "slot_b": SlotState(name="slot_b", release_id=None, healthy=True),
        }
    )
    history: List[str] = field(default_factory=list)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_state(state_path: Path) -> OtaState:
    if not state_path.exists():
        return OtaState()
    raw = json.loads(state_path.read_text(encoding="utf-8"))
    slots = {k: SlotState(**v) for k, v in raw.get("slots", {}).items()}
    return OtaState(
        active_slot=raw.get("active_slot", "slot_a"),
        staged_slot=raw.get("staged_slot", "slot_b"),
        pending_trial=raw.get("pending_trial", False),
        boot_failures=raw.get("boot_failures", 0),
        slots=slots,
        history=raw.get("history", []),
    )


def save_state(state: OtaState, state_path: Path) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "active_slot": state.active_slot,
        "staged_slot": state.staged_slot,
        "pending_trial": state.pending_trial,
        "boot_failures": state.boot_failures,
        "slots": {k: vars(v) for k, v in state.slots.items()},
        "history": state.history,
    }
    state_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def stage_and_switch(
    manifest_path: Path,
    state_path: Path,
    artifacts_dir: Path,
    available_ram_mb: int,
    verify_hashes: bool,
) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    state = load_state(state_path)
    release_id = manifest["release_id"]

    for art in manifest.get("artifacts", []):
        req_ram = int(art.get("min_ram_mb", 0))
        if available_ram_mb < req_ram:
            raise RuntimeError(
                f"RAM tidak mencukupi untuk {art['component']}: butuh {req_ram} MB, tersedia {available_ram_mb} MB."
            )
        pkg_path = artifacts_dir / art["package_uri"]
        if verify_hashes:
            if not pkg_path.exists():
                raise FileNotFoundError(f"Artefak tidak ditemukan untuk verifikasi hash: {pkg_path}")
            actual_hash = sha256_file(pkg_path)
            expected_hash = art["sha256"]
            if actual_hash != expected_hash:
                raise ValueError(
                    f"Hash mismatch pada {art['component']}: ekspektasi {expected_hash}, aktual {actual_hash}"
                )

    target_slot = "slot_b" if state.active_slot == "slot_a" else "slot_a"
    previous_slot = state.active_slot

    state.slots[target_slot] = SlotState(
        name=target_slot,
        release_id=release_id,
        healthy=True,
    )
    state.active_slot = target_slot
    state.staged_slot = previous_slot
    state.pending_trial = True
    state.boot_failures = 0
    state.history.append(f"STAGED_AND_SWITCHED: {release_id} -> {target_slot} (prev={previous_slot})")

    save_state(state, state_path)
    print(f"[OTA] Rilis '{release_id}' diaktifkan di {target_slot} (mode uji coba / pending_trial=True).")


def evaluate_health(
    manifest_path: Path,
    state_path: Path,
    health_ok: bool,
) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    max_retries = int(manifest.get("rollout_policy", {}).get("max_boot_retries", 2))
    auto_rollback = bool(manifest.get("rollout_policy", {}).get("auto_rollback", True))
    state = load_state(state_path)

    if not state.pending_trial:
        print("[OTA] Tidak ada pembaruan dalam status uji coba (pending_trial=False).")
        return

    current = state.slots[state.active_slot]
    if health_ok:
        current.healthy = True
        state.pending_trial = False
        state.boot_failures = 0
        state.history.append(f"COMMITTED: {state.active_slot} ({current.release_id}) sehat.")
        save_state(state, state_path)
        print(f"[OTA] Health-check lulus. {state.active_slot} ({current.release_id}) ditetapkan permanen.")
        return

    state.boot_failures += 1
    current.healthy = False
    state.history.append(
        f"HEALTH_FAIL: {state.active_slot} ({current.release_id}) gagal (percobaan {state.boot_failures}/{max_retries})."
    )

    if auto_rollback and state.boot_failures >= max_retries:
        fallback_slot = state.staged_slot
        fallback = state.slots.get(fallback_slot)
        if fallback and fallback.release_id:
            state.active_slot = fallback_slot
            state.staged_slot = current.name
            state.pending_trial = False
            state.boot_failures = 0
            state.history.append(
                f"ROLLBACK: kembali ke {fallback_slot} ({fallback.release_id}) dari {current.name}."
            )
            save_state(state, state_path)
            print(
                f"[OTA] Rollback otomatis dijalankan ke {fallback_slot} ({fallback.release_id})."
            )
            return

    save_state(state, state_path)
    print(
        f"[OTA] Health-check gagal ({state.boot_failures}/{max_retries}). Menunggu evaluasi ulang / rollback."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Pengelola simulasi Zero-Touch OTA A/B.")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("ops_deployment/zero_touch_ota/manifest.example.json"),
        help="Path manifes OTA.",
    )
    parser.add_argument(
        "--state-file",
        type=Path,
        default=Path("ops_deployment/zero_touch_ota/state.json"),
        help="Path berkas status slot A/B.",
    )
    parser.add_argument(
        "--artifacts-dir",
        type=Path,
        default=Path("ops_deployment/zero_touch_ota"),
        help="Direktori dasar artefak paket.",
    )
    parser.add_argument(
        "--ram-mb",
        type=int,
        default=1024,
        help="Kapasitas RAM tersedia pada simpul target (MB).",
    )
    parser.add_argument(
        "--verify-hashes",
        action="store_true",
        help="Wajibkan verifikasi SHA-256 berkas artefak di disk.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("stage", help="Validasi manifes dan pindah ke slot pasif (mode uji coba).")

    health_p = sub.add_parser("health", help="Laporkan hasil health-check pada slot aktif.")
    health_p.add_argument(
        "--ok",
        action="store_true",
        help="Tandai health-check berhasil (commit slot).",
    )
    health_p.add_argument(
        "--fail",
        action="store_true",
        help="Tandai health-check gagal (picu retry / rollback).",
    )

    args = parser.parse_args()
    if args.command == "stage":
        stage_and_switch(
            manifest_path=args.manifest,
            state_path=args.state_file,
            artifacts_dir=args.artifacts_dir,
            available_ram_mb=args.ram_mb,
            verify_hashes=args.verify_hashes,
        )
    elif args.command == "health":
        if args.ok == args.fail:
            raise ValueError("Pilih salah satu opsi: --ok atau --fail.")
        evaluate_health(
            manifest_path=args.manifest,
            state_path=args.state_file,
            health_ok=args.ok,
        )


if __name__ == "__main__":
    main()