import os

VALUES = [-1] * 256
MULTIPLIERS = [10] * 256
for _d in range(10):
    VALUES[48 + _d] = _d
for _i in range(26):
    VALUES[65 + _i] = 10 + _i
    MULTIPLIERS[65 + _i] = 100
UPPERCASE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz", b"ABCDEFGHIJKLMNOPQRSTUVWXYZ"
)


def outcome(cc: bytes, valid: bool) -> bytes:
    return cc + (b" VALID" if valid else b" INVALID")


def mixed_remainder(line: bytes) -> int:
    remainder = 0
    for byte in line[4:]:
        value = VALUES[byte]
        if value < 0:
            return -1
        remainder = (remainder * MULTIPLIERS[byte] + value) % 97
    for byte in line[:4]:
        remainder = (remainder * MULTIPLIERS[byte] + VALUES[byte]) % 97
    return remainder


def check_line(raw: bytes) -> bytes:
    line = raw.translate(UPPERCASE, b" ")
    if len(line) < 2 or not (65 <= line[0] <= 90 and 65 <= line[1] <= 90):
        return b"XX INVALID"
    cc = line[:2]
    n = len(line)
    if n < 15 or n > 34:
        return outcome(cc, False)
    if not (48 <= line[2] <= 57 and 48 <= line[3] <= 57):
        return outcome(cc, False)

    body = line[4:]
    if body.isdigit():
        prefix = (VALUES[line[0]] * 100 + VALUES[line[1]]) * 100
        prefix += (line[2] - 48) * 10 + (line[3] - 48)
        return outcome(cc, (int(body) * 1000000 + prefix) % 97 == 1)
    return outcome(cc, mixed_remainder(line) == 1)


def validate(data: bytes) -> bytes:
    lines = data.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    if not lines:
        return b""
    return b"\n".join(check_line(line) for line in lines) + b"\n"


def main() -> None:
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), "rb") as handle:
            data = handle.read()
        with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as handle:
            handle.write(validate(data))


if __name__ == "__main__":
    main()
