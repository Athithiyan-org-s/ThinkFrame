"""Prepare an offline Supabase workdir for a first replay of the preserved media and budget history."""
import argparse
import hashlib
from pathlib import Path
import shutil

SOURCE = Path(__file__).resolve().parents[1] / "supabase"
REPAIRS = {
    "20261214028000_private_media_formats.sql": (
        "e36f4e3913f827457b0db03fb1dff86ba4fbfe74", "20261214042000_private_formats_repair.sql"),
    "20261214029000_objective_aggregate_caps.sql": (
        "1784b1ef15882a4d1f6d0e3e44cf9c8f31dc9ba8", "20261214040000_hosted_budget_repair.sql"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New directory outside the checkout")
    target = parser.parse_args().destination.resolve()
    if target.is_relative_to(SOURCE.parent):
        parser.error("Use a new workdir outside the checkout.")
    migrations = SOURCE / "migrations"
    for name, (expected, _) in REPAIRS.items():
        data = (migrations / name).read_bytes().replace(b"\r\n", b"\n")
        blob = b"blob %d\0" % len(data) + data
        if hashlib.sha1(blob, usedforsecurity=False).hexdigest() != expected:
            parser.error(f"Unrecognized {name}. Reconcile its contents before replay.")
    target.mkdir(mode=0o700, exist_ok=False)
    dest = target / "supabase"
    (dest / "migrations").mkdir(parents=True)
    for name in ("config.toml", "seed.sql"):
        shutil.copyfile(SOURCE / name, dest / name)
    for source in sorted(migrations.glob("*.sql")):
        replacement = migrations / REPAIRS[source.name][1] if source.name in REPAIRS else source
        shutil.copyfile(replacement, dest / "migrations" / source.name)
    print("Prepared offline migration sources in", dest)


if __name__ == "__main__":
    main()
