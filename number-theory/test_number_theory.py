"""
number_theory.py 테스트

실행:
    python3 test_number_theory.py      (pytest 없이 실행 가능)
    pytest test_number_theory.py       (pytest 가 있으면)

원칙:
    - 손으로 검산 가능한 작은 예시
    - 엣지 케이스 (0, 1, 음수, 모듈러보다 큰 값)
    - 실패해야 하는 입력 (ValueError)
    - 큰 랜덤 입력을 파이썬 내장 함수(math.gcd, pow)와 비교
      내장 함수는 여기서 "정답 기준"으로만 쓰고, 구현에서는 쓰지 않는다.
    - pow(a, -1, n) 사용 때문에 Python 3.8 이상 필요
"""
import math
import random

from number_theory import (
    crt,
    euler_phi,
    euler_phi_fast,
    extended_gcd,
    factorize,
    gcd,
    mod_inverse,
    power,
    power_mod,
    rsa_decrypt,
    rsa_decrypt_crt,
    rsa_encrypt,
    rsa_generate_keys,
)

# 시드를 고정해서 실패하면 같은 입력으로 다시 재현할 수 있게 한다.
random.seed(2026)


def expect_value_error(func, *args):
    """func(*args) 가 ValueError 를 던지는지 확인한다."""
    try:
        func(*args)
    except ValueError:
        return
    raise AssertionError(f"{func.__name__}{args} 는 ValueError 를 던져야 한다")


# -----------------------------------------------------------------------------
def test_gcd():
    assert gcd(72, 52) == 4
    assert gcd(52, 72) == 4            # 순서가 바뀌어도 같다
    assert gcd(0, 5) == 5
    assert gcd(5, 0) == 5
    assert gcd(0, 0) == 0              # 관례
    assert gcd(-4, 18) == 2            # 음수 (mod 결과 14와 헷갈리지 않기)
    assert gcd(3233, 4087) == 61       # 61*53, 61*67: 공유 소수
    for _ in range(10000):
        a = random.randint(-10**12, 10**12)
        b = random.randint(-10**12, 10**12)
        assert gcd(a, b) == math.gcd(a, b)


def test_extended_gcd():
    assert extended_gcd(72, 52) == (4, -5, 7)
    assert extended_gcd(177, 15) == (3, -1, 12)
    for _ in range(10000):
        a = random.randint(0, 10**12)
        b = random.randint(0, 10**12)
        g, x, y = extended_gcd(a, b)
        assert g == math.gcd(a, b)
        assert x * a + y * b == g      # Bézout 항등식


def test_mod_inverse():
    assert mod_inverse(3, 7) == 5
    assert mod_inverse(7, 40) == 23
    assert mod_inverse(-3, 7) == 2     # 음수 입력
    assert mod_inverse(10, 7) == 5     # n보다 큰 입력 (10 ≡ 3)
    assert mod_inverse(39, 40) == 39   # -1의 역원은 -1
    assert mod_inverse(5, 1) == 0      # Z_1 에서는 모든 수가 0
    expect_value_error(mod_inverse, 52, 72)   # gcd = 4
    expect_value_error(mod_inverse, 0, 7)     # gcd = 7
    expect_value_error(mod_inverse, 3, 0)     # 모듈러 0
    for _ in range(10000):
        n = random.randint(2, 10**12)
        a = random.randint(1, n - 1)
        if math.gcd(a, n) == 1:
            inv = mod_inverse(a, n)
            assert inv == pow(a, -1, n)
            assert a * inv % n == 1


def test_euler_phi():
    assert euler_phi(1) == 1
    assert euler_phi(8) == 4           # 1, 3, 5, 7
    assert euler_phi(89) == 88         # 소수 p 이면 p - 1
    assert euler_phi_fast(360) == 96
    assert euler_phi_fast(55) == 40    # (5-1)(11-1)
    expect_value_error(euler_phi, 0)
    # 정의대로 센 값과 공식 값이 일치하는지
    for n in range(1, 1000):
        assert euler_phi(n) == euler_phi_fast(n)


def test_factorize():
    assert factorize(1) == []
    assert factorize(2) == [2]
    assert factorize(360) == [2, 2, 2, 3, 3, 5]
    assert factorize(97) == [97]                   # 소수
    assert factorize(2**10) == [2] * 10
    assert factorize(9973 * 9967) == [9967, 9973]  # 큰 소수 두 개의 곱
    for n in range(1, 5000):
        factors = factorize(n)
        assert math.prod(factors) == n             # 곱하면 원래 수
        assert factors == sorted(factors)          # 오름차순
        for p in factors:
            assert factorize(p) == [p]             # 각 인수는 소수


def test_power():
    assert power(2, 10) == 1024
    assert power(3, 0) == 1
    assert power(0, 0) == 1            # 파이썬 0**0 관례와 같음
    assert power(-2, 5) == -32
    assert power(2, -3) == 0.125
    for _ in range(1000):
        x = random.randint(-1000, 1000)
        k = random.randint(0, 200)
        assert power(x, k) == x ** k


def test_power_mod():
    assert power_mod(4, 13, 497) == 445
    assert power_mod(3, 13, 7) == 3
    assert power_mod(3, -1, 7) == 5    # 음수 지수 = 역원
    assert power_mod(5, 0, 1) == 0     # mod 1
    assert power_mod(5, 0, 7) == 1
    expect_value_error(power_mod, 2, -1, 4)   # 2는 mod 4 역원 없음
    for _ in range(10000):
        n = random.randint(1, 10**12)
        x = random.randint(-10**12, 10**12)
        k = random.randint(0, 10**12)
        assert power_mod(x, k, n) == pow(x, k, n)
    for _ in range(1000):
        n = random.randint(2, 10**12)
        x = random.randint(1, n - 1)
        k = random.randint(1, 10**6)
        if math.gcd(x, n) == 1:
            assert power_mod(x, -k, n) == pow(x, -k, n)


def test_euler_theorem():
    # gcd(a, n) = 1 이면 a^φ(n) ≡ 1 (mod n)
    for _ in range(1000):
        n = random.randint(2, 10**6)
        a = random.randint(1, n - 1)
        if gcd(a, n) == 1:
            assert power_mod(a, euler_phi_fast(n), n) == 1


def test_crt():
    assert crt([2, 3, 2], [3, 5, 7]) == 23
    assert crt([1, 2, 3], [5, 7, 11]) == 366
    assert crt([2, 3, 6], [7, 11, 24]) == 366   # 24는 소수가 아니지만 7, 11과 서로소
    assert crt([-1], [7]) == 6
    assert crt([0, 0], [5, 7]) == 0
    expect_value_error(crt, [1, 2], [4, 6])     # 서로소 아님
    expect_value_error(crt, [1, 2], [3])        # 길이 다름
    expect_value_error(crt, [], [])             # 빈 입력
    # x를 먼저 정하고 나머지를 만든 뒤, crt 가 정확히 x를 복원하는지 (유일성)
    primes = [q for q in range(2, 2000) if factorize(q) == [q]]
    for _ in range(2000):
        moduli = random.sample(primes, random.randint(1, 6))
        M = math.prod(moduli)
        x = random.randint(0, M - 1)
        assert crt([x % m for m in moduli], moduli) == x


def test_rsa():
    n, e, d = rsa_generate_keys(61, 53, 17)
    assert (n, e, d) == (3233, 17, 2753)
    assert rsa_encrypt(65, n, e) == 2790
    assert rsa_decrypt(2790, n, d) == 65
    expect_value_error(rsa_generate_keys, 61, 53, 3)   # gcd(3, 3120) = 3
    # 모든 메시지가 암호화 -> 복호화로 복원되는지 (CRT 버전 포함)
    for m in range(n):
        c = rsa_encrypt(m, n, e)
        assert rsa_decrypt(c, n, d) == m
        assert rsa_decrypt_crt(c, 61, 53, d) == m


# -----------------------------------------------------------------------------
if __name__ == "__main__":
    # test_ 로 시작하는 함수를 정의된 순서대로 모두 실행한다.
    tests = [f for name, f in list(globals().items()) if name.startswith("test_") and callable(f)]
    for t in tests:
        t()
        print(f"ok   {t.__name__}")
    print(f"\n{len(tests)}개 테스트 모두 통과")
