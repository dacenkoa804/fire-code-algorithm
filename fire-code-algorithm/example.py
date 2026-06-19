from fire_code import FireCode, PolynomialGF2

if __name__ == "__main__":
    # b=3, p(x) = x^4 + x + 1
    p_x = 0b10011
    fire = FireCode(max_burst_length=3, poly_p=p_x)

    print(f"{fire}")
    print(f"   Info bits k={fire.message_size}, check bits r={fire.check_bits_count}, n={fire.code_length}\n")

    original = 0b110101
    encoded = fire.encode(original)
    print(f" Original : {PolynomialGF2.to_binary(original, fire.message_size)}")
    print(f" Encoded  : {PolynomialGF2.to_binary(encoded, fire.code_length)}")

    received = fire.inject_burst_error(encoded, position=4, length=3)
    print(f" Received : {PolynomialGF2.to_binary(received, fire.code_length)} (error bits 4..6)")

    corrected = fire.decode(received)
    print(f" Corrected: {PolynomialGF2.to_binary(corrected, fire.code_length)}")

    if corrected == encoded:
        print("✓ Burst error successfully corrected!")
    else:
        print("✗ Error correction failed")