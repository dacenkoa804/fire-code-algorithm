class PolynomialGF2:
    """Вспомогательный класс для арифметики многочленов над полем GF(2)"""

    @staticmethod
    def degree(poly: int) -> int:
        """Степень многочлена (позиция старшего единичного бита)"""
        return poly.bit_length() - 1 if poly else -1

    @staticmethod
    def divmod_gf2(dividend: int, divisor: int) -> tuple[int, int]:
        """Деление многочленов над GF(2). Возвращает (частное, остаток)"""
        if divisor == 0:
            raise ValueError("Division by zero polynomial")

        divisor_degree = PolynomialGF2.degree(divisor)
        quotient = 0
        remainder = dividend

        while PolynomialGF2.degree(remainder) >= divisor_degree:
            shift = PolynomialGF2.degree(remainder) - divisor_degree
            quotient ^= (1 << shift)
            remainder ^= (divisor << shift)

        return quotient, remainder

    @staticmethod
    def multiply(p: int, q: int) -> int:
        """Умножение многочленов над GF(2)"""
        result = 0
        while q:
            if q & 1:
                result ^= p
            p <<= 1
            q >>= 1
        return result

    @staticmethod
    def to_binary(poly: int, width: int = 0) -> str:
        """Представление многочлена в виде бинарной строки (старший бит слева)"""
        return bin(poly)[2:].zfill(width)


class FireCode:
    """Реализация циклического кода Файра для коррекции пакетных ошибок"""

    def __init__(self, max_burst_length: int, poly_p: int):
        """
        :param max_burst_length: максимальная длина пакета ошибок (b)
        :param poly_p: неприводимый многочлен p(x), deg(p) >= b
        """
        if PolynomialGF2.degree(poly_p) < max_burst_length:
            raise ValueError("Degree of p(x) must be >= max_burst_length")

        self.max_burst_length = max_burst_length
        self.poly_p = poly_p
        self.degree_p = PolynomialGF2.degree(poly_p)

        # c = 2b - 1
        self.param_c = 2 * self.max_burst_length - 1
        x_c_plus_1 = (1 << self.param_c) ^ 1  # x^c + 1

        # g(x) = p(x) * (x^c + 1)
        self.generator_poly = PolynomialGF2.multiply(self.poly_p, x_c_plus_1)
        self.check_bits_count = PolynomialGF2.degree(self.generator_poly)

        # Находим длину кода n
        self.code_length = self._compute_code_length()
        self.message_size = self.code_length - self.check_bits_count  # k = n - r

    def _compute_code_length(self) -> int:
        """Ищет минимальное n, при котором g(x) делит x^n + 1"""
        n = self.check_bits_count + 1
        max_search = 500
        while n <= max_search:
            x_n_plus_1 = (1 << n) ^ 1
            _, remainder = PolynomialGF2.divmod_gf2(x_n_plus_1, self.generator_poly)
            if remainder == 0:
                return n
            n += 1
        raise RuntimeError("Could not find suitable code length n")

    def encode(self, message: int) -> int:
        """Систематическое кодирование"""
        if message.bit_length() > self.message_size:
            raise ValueError(f"Message exceeds {self.message_size} bits")

        shifted_message = message << self.check_bits_count
        _, remainder = PolynomialGF2.divmod_gf2(shifted_message, self.generator_poly)
        codeword = shifted_message ^ remainder
        return codeword

    def decode(self, received: int) -> int:
        """Декодирование с коррекцией пакетных ошибок длины <= b"""
        _, syndrome = PolynomialGF2.divmod_gf2(received, self.generator_poly)
        if syndrome == 0:
            return received  # Ошибок нет

        n = self.code_length
        b = self.max_burst_length

        for position in range(n):
            for length in range(1, b + 1):
                # Перебор всех паттернов заданной длины
                for pattern in range(1, 1 << length):
                    # Пакет должен начинаться и заканчиваться на 1
                    if not (pattern & 1) or not (pattern & (1 << (length - 1))):
                        continue

                    error_poly = pattern << position
                    candidate = received ^ error_poly

                    _, remainder = PolynomialGF2.divmod_gf2(candidate, self.generator_poly)
                    if remainder == 0:
                        return candidate  # Найдено исправление

        return received  # Ошибка не исправлена

    def inject_burst_error(self, codeword: int, position: int, length: int, pattern: int = None) -> int:
        """Утилита для моделирования ошибки (тесты)"""
        if pattern is None:
            pattern = (1 << (length - 1)) | 1  # Минимальный пакет: 1...1
        error = pattern << position
        return codeword ^ error

    def __repr__(self):
        return (f"FireCode(burst={self.max_burst_length}, n={self.code_length}, "
                f"k={self.message_size}, r={self.check_bits_count}, "
                f"g(x)={PolynomialGF2.to_binary(self.generator_poly)})")