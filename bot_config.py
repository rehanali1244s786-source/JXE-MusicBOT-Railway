from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRACK = str(ROOT / "s1.mp3")


def read_accounts(path=None):
    path = Path(path) if path is not None else ROOT / "accounts.txt"
    if not path.exists():
        return []
    accounts = []
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        uid, _, password = line.partition(":")
        uid, password = uid.strip(), password.strip()
        if not uid.isascii() or not uid.isdecimal() or not password:
            raise ValueError(f"{path.name} line {number} requires numeric UID:password")
        accounts.append((uid, password))
    return accounts
