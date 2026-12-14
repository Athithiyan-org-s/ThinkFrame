"""Prepare an offline Supabase workdir for a first replay of the preserved media and budget history."""
import argparse
import hashlib
from pathlib import Path
import shutil

SOURCE = Path(__file__).resolve().parents[1] / "supabase"
HISTORICAL_REPAIRS = {
    "20261214028000_private_media_formats.sql": (
        "e36f4e3913f827457b0db03fb1dff86ba4fbfe74", "20261214042000_private_formats_repair.sql"),
    "20261214029000_objective_aggregate_caps.sql": (
        "1784b1ef15882a4d1f6d0e3e44cf9c8f31dc9ba8", "20261214040000_hosted_budget_repair.sql"),
}
REPAIRED_BLOBS = {
    "20261214028000_private_media_formats.sql": "4e6eba59f228a2f2559e58abe1c45b14c8069d81",
    "20261214029000_objective_aggregate_caps.sql": "960ca096b679873e89d1b92084b71b19e7904fb5",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New directory outside the checkout")
    target = parser.parse_args().destination.resolve()
    if target.is_relative_to(SOURCE.parent):
        parser.error("Use a new workdir outside the checkout.")
    migrations = SOURCE / "migrations"
    replacements = {}
    for name, (historical, repair) in HISTORICAL_REPAIRS.items():
        data = (migrations / name).read_bytes().replace(b"\r\n", b"\n")
        blob = b"blob %d\0" % len(data) + data
        digest = hashlib.sha1(blob, usedforsecurity=False).hexdigest()
        if digest == historical:
            replacements[name] = repair
        elif digest != REPAIRED_BLOBS[name]:
            parser.error(f"Unrecognized {name}. Reconcile its contents before replay.")
    target.mkdir(mode=0o700, exist_ok=False)
    dest = target / "supabase"
    (dest / "migrations").mkdir(parents=True)
    for name in ("config.toml", "seed.sql"):
        shutil.copyfile(SOURCE / name, dest / name)
    for source in sorted(migrations.glob("*.sql")):
        replacement = migrations / replacements.get(source.name, source.name)
        shutil.copyfile(replacement, dest / "migrations" / source.name)
    print("Prepared offline migration sources in", dest)


if __name__ == "__main__":
    main()
