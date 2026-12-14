"""Prepare an offline Supabase workdir for a first replay through 20261214029000."""
import argparse
import hashlib
from pathlib import Path
import shutil

SOURCE = Path(__file__).resolve().parents[1] / "supabase"
BROKEN = "20261214029000_objective_aggregate_caps.sql"
REPAIR = "20261214040000_hosted_budget_repair.sql"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New directory outside the checkout")
    target = parser.parse_args().destination.resolve()
    if target.is_relative_to(SOURCE.parent):
        parser.error("Use a new workdir outside the checkout.")
    migrations = SOURCE / "migrations"
    data = (migrations / BROKEN).read_bytes().replace(b"\r\n", b"\n")
    blob = b"blob %d\0" % len(data) + data
    if hashlib.sha1(blob, usedforsecurity=False).hexdigest() != "1784b1ef15882a4d1f6d0e3e44cf9c8f31dc9ba8":
        parser.error("Unrecognized historical migration. Reconcile its contents before replay.")
    target.mkdir(mode=0o700, exist_ok=False)
    dest = target / "supabase"
    (dest / "migrations").mkdir(parents=True)
    for name in ("config.toml", "seed.sql"):
        shutil.copyfile(SOURCE / name, dest / name)
    for source in sorted(migrations.glob("*.sql")):
        replacement = migrations / REPAIR if source.name == BROKEN else source
        shutil.copyfile(replacement, dest / "migrations" / source.name)
    print("Prepared offline migration sources in", dest)


if __name__ == "__main__":
    main()
