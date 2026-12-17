with open("build/hardware.fs", "r") as f:
    bits = "".join(
        line.strip() for line in f if line.strip() and not line.startswith("//")
    )

with open("build/hardware.bin", "wb") as f:
    f.write(int(bits, 2).to_bytes(len(bits) // 8, byteorder="big"))
