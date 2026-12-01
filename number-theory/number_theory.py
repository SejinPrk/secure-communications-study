"""
암호학을 위한 기초 정수론 알고리즘 (개인 공부용 구현)

RSA 같은 공개키 암호를 이해하는 데 필요한 정수론 도구를 직접 구현한 코드.
모든 알고리즘은 재귀 없이 반복문(iterative)으로만 작성했다.

    1. gcd             유클리드 알고리즘으로 최대공약수
    2. extended_gcd    확장 유클리드 알고리즘 (Bézout 계수)
    3. mod_inverse     모듈러 곱셈 역원
    4. euler_phi       오일러 피 함수 (정의대로 세기)
       factorize       시행 나눗셈 소인수분해
       euler_phi_fast  오일러 피 함수 (곱 공식)
    5. power           빠른 거듭제곱 (square-and-multiply)
       power_mod       모듈러 빠른 거듭제곱
    6. crt             중국인의 나머지 정리
    7. rsa_*           위 도구를 조합한 장난감 RSA

이론 설명: docs/theory.md
테스트:    python3 test_number_theory.py
"""


# =============================================================================
# 1. 최대공약수: 유클리드 알고리즘
# =============================================================================
def gcd(a, b):
    """a와 b의 최대공약수를 반환한다. 음수도 받는다. gcd(0, 0)은 관례상 0."""
    # 나누어떨어지는지 여부는 부호와 상관없다 (-12의 약수 = 12의 약수).
    # 그래서 절댓값으로 바꿔서 시작한다.
    a, b = abs(a), abs(b)

    # 핵심 성질: gcd(a, b) = gcd(b, a mod b)
    #   a = q*b + r 이라 하면,
    #   d가 a, b를 둘 다 나누면 r = a - q*b 도 나누고,
    #   d가 b, r을 둘 다 나누면 a = q*b + r 도 나눈다.
    #   즉 (a, b)와 (b, r)의 공약수 집합이 완전히 같다.
    #
    # 나머지는 항상 0 <= a % b < b 이므로 b는 매 반복마다 엄격하게 줄어든다.
    # 음수가 될 수는 없으니 언젠가 0이 되고, 루프는 반드시 끝난다.
    #
    # 예) (72, 52) -> (52, 20) -> (20, 12) -> (12, 8) -> (8, 4) -> (4, 0)  => 4
    while b != 0:
        # 파이썬 동시 대입: 오른쪽을 먼저 전부 계산한 다음 왼쪽에 넣는다.
        # 그래서 임시 변수 없이 (a, b) <- (b, a mod b) 가 된다.
        # a < b 여도 첫 반복에서 a % b == a 가 되어 자동으로 자리가 바뀐다.
        a, b = b, a % b

    # 종료 조건: gcd(a, 0) = a  (0은 모든 수로 나누어떨어지므로)
    return a


# =============================================================================
# 2. 확장 유클리드 알고리즘
# =============================================================================
def extended_gcd(a, b):
    """(g, x, y)를 반환한다. g = gcd(a, b) 이고 x*a + y*b = g 를 만족한다.

    a, b >= 0 을 가정한다. (음수는 호출하는 쪽에서 먼저 정리한다.)
    """
    # gcd()와 몫/나머지 진행은 완전히 같다.
    # 차이는 각 나머지 r을 "r = x*a + y*b" 꼴로 계속 같이 기록한다는 것.
    #
    # (r, x, y)를 한 행으로 보면 시작 두 행은 자명하다.
    #   a = 1*a + 0*b   ->  (a, 1, 0)
    #   b = 0*a + 1*b   ->  (b, 0, 1)
    #
    # 새 행 = 이전 행 - q * 현재 행   (r, x, y 세 칸에 똑같은 연산)
    # 선형 연산이라 "r = x*a + y*b" 관계(불변식)가 모든 행에서 유지된다.
    #
    # 예) a = 72, b = 52
    #     q |  r |  x |  y |  검산
    #     - | 72 |  1 |  0 |
    #     - | 52 |  0 |  1 |
    #     1 | 20 |  1 | -1 |  20 =  1*72 - 1*52
    #     2 | 12 | -2 |  3 |  12 = -2*72 + 3*52
    #     1 |  8 |  3 | -4 |   8 =  3*72 - 4*52
    #     1 |  4 | -5 |  7 |   4 = -5*72 + 7*52   <- 마지막 0 아닌 나머지 = gcd
    #     2 |  0 |    |    |  종료
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1

    while r != 0:
        q = old_r // r                  # 몫 (gcd()와 같은 몫)
        old_r, r = r, old_r - q * r     # 보통의 유클리드 한 단계 (old_r - q*r = old_r % r)
        old_x, x = x, old_x - q * x     # x 칸에도 같은 연산
        old_y, y = y, old_y - q * y     # y 칸에도 같은 연산

    # 루프가 끝나면 old_r 이 마지막 0 아닌 나머지, 즉 gcd 이다.
    return old_r, old_x, old_y


# =============================================================================
# 3. 모듈러 곱셈 역원
# =============================================================================
def mod_inverse(a, n):
    """a * x ≡ 1 (mod n) 을 만족하는 x (0 <= x < n)를 반환한다.

    gcd(a, n) != 1 이면 역원이 없으므로 ValueError 를 던진다.
    """
    if n < 1:
        raise ValueError("모듈러 n은 1 이상이어야 한다")

    # a를 먼저 [0, n) 범위로 줄인다.
    #  - 음수 a, n보다 큰 a 둘 다 처리된다.
    #  - a ≡ a' (mod n) 이면 역원도 같으니 결과가 바뀌지 않는다.
    #  - gcd(a mod n, n) = gcd(a, n) 이라 역원 존재 여부도 그대로다 (1번 성질).
    #  - extended_gcd 가 0 이상의 입력을 가정하기 때문에도 필요하다.
    #  원래 a는 에러 메시지에 쓰려고 덮어쓰지 않고 남겨 둔다.
    r = a % n

    # x*r + y*n = g
    g, x, _ = extended_gcd(r, n)

    # 역원 존재  <=>  gcd(a, n) = 1
    #  (⇐) g = 1 이면 x*r + y*n = 1. 양변에 mod n 을 취하면 y*n 항이 사라져
    #      r*x ≡ 1 (mod n). 즉 x가 역원이다.
    #  (⇒) a*x ≡ 1 이면 어떤 k에 대해 a*x + n*k = 1.
    #      a와 n의 공약수 d는 좌변을 나누므로 1도 나눈다 -> d = 1.
    if g != 1:
        raise ValueError(f"{a}의 mod {n} 역원은 없다 (gcd = {g})")

    # x는 음수일 수 있다. 예) 7의 mod 40 역원을 구하면 x = -17
    # % n 으로 0 ~ n-1 범위의 표준 대표값으로 맞춘다: -17 % 40 = 23
    #
    # 실패를 0으로 표시하지 않고 예외를 던지는 이유:
    #   n = 1 이면 정답 자체가 0 이라서 (Z_1 에서는 1 ≡ 0) 구분할 수 없다.
    return x % n


# =============================================================================
# 4. 오일러 피 함수와 소인수분해
# =============================================================================
def euler_phi(n):
    """오일러 피 함수 φ(n): 1 ~ n 중 n과 서로소인 수의 개수. 정의대로 센다.

    O(n log n)이라 느리다. euler_phi_fast 를 검증하는 기준으로 쓴다.
    """
    if n < 1:
        raise ValueError("n은 1 이상이어야 한다")

    count = 0
    # n까지 포함해서 센다. gcd(n, n) = n 이므로 n = 1 일 때만 n 자신이 세어진다.
    # 덕분에 φ(1) = 1 관례가 특별 처리 없이 맞는다.
    for k in range(1, n + 1):
        if gcd(k, n) == 1:
            count += 1
    return count


def factorize(n):
    """n의 소인수를 중복 포함해 오름차순 리스트로 반환한다 (시행 나눗셈).

    예) factorize(360) = [2, 2, 2, 3, 3, 5],  factorize(1) = []
    """
    if n < 1:
        raise ValueError("n은 1 이상이어야 한다")

    factors = []

    # 2는 따로 처리하고, 이후로는 홀수만 검사한다 (검사 횟수가 절반으로 줄어듦).
    while n % 2 == 0:
        factors.append(2)
        n //= 2

    p = 3
    # √n 까지만 보면 충분하다:
    #   n이 합성수 a*b 라면 a, b 중 하나는 반드시 √n 이하다.
    # math.sqrt(n)은 float 연산이라 큰 수에서 오차가 생길 수 있어서
    # 정수 곱셈 p * p <= n 으로 비교한다.
    # n이 루프 중에 계속 작아지므로 종료 조건도 그만큼 빨리 만족된다.
    while p * p <= n:
        # 같은 소수로 나누어떨어지는 동안 계속 나눈다 -> 중복도(지수)가 보존된다.
        while n % p == 0:
            factors.append(p)
            n //= p
        # p가 9, 15 같은 합성수여도 문제없다.
        # 그 소인수(3, 5)는 이미 다 나눠서 없앴으니 절대 나누어떨어지지 않는다.
        p += 2

    # 루프가 끝났는데 1보다 큰 수가 남았다면 그 수는 소수다.
    # (합성수였다면 √ 이하의 소인수가 루프에서 이미 발견됐어야 한다.)
    if n > 1:
        factors.append(n)

    # 최악의 경우(n이 큰 소수) O(√n). RSA 크기의 n(2048비트)이면 √n ≈ 2^1024 번
    # 시도해야 해서 현실적으로 불가능하다. 이 "인수분해의 어려움"이 RSA 안전성의 근거.
    return factors


def euler_phi_fast(n):
    """φ(n) = n * ∏(1 - 1/p) 공식으로 계산한다. (p는 n의 서로 다른 소인수)

    비용은 소인수분해 O(√n)이 전부라서 정의대로 세는 것보다 훨씬 빠르다.
    """
    if n < 1:
        raise ValueError("n은 1 이상이어야 한다")

    phi = n
    # 공식은 "서로 다른" 소인수만 쓰므로 set 으로 중복을 없앤다.
    # 예) 360 = 2^3 * 3^2 * 5  ->  {2, 3, 5}
    for p in set(factorize(n)):
        # n * (1 - 1/p) 를 float 로 계산하면 큰 n에서 반올림 오차가 생긴다.
        # 같은 값을 정수 연산으로 바꾼다:  n * (1 - 1/p) = n // p * (p - 1)
        # 아직 처리하지 않은 소인수 p는 phi 안에 그대로 남아 있으므로
        # phi // p 는 항상 정확히 나누어떨어진다.
        # 먼저 나누고 나중에 곱해서 중간값도 작게 유지된다.
        phi = phi // p * (p - 1)

    # 예) φ(360) = 360 * 1/2 * 2/3 * 4/5 = 96
    #     φ(55)  = 55 * 4/5 * 10/11     = 40 = (5-1)(11-1)
    return phi


# =============================================================================
# 5. 빠른 거듭제곱: square-and-multiply
# =============================================================================
def power(x, k):
    """x ** k 를 square-and-multiply 로 계산한다. k < 0 이면 float 를 반환한다."""
    # 음수 지수: x^(-k) = 1 / x^k
    # 여기서 power(x, -k)를 다시 부르면 재귀가 된다.
    # 대신 플래그만 기억해 두고 마지막에 한 번 뒤집는다.
    negative = k < 0
    k = abs(k)

    result = 1
    base = x    # x^1, x^2, x^4, x^8, ... 순서로 커지는 "동전"

    # 아이디어: 지수를 이진수로 보면 x^k 는 동전 몇 개의 곱이다.
    #   13 = 1101(2) = 8 + 4 + 1   ->   x^13 = x^8 * x^4 * x^1
    # 동전은 제곱만 반복하면 차례로 만들어지고, 비트가 1인 동전만 곱하면 된다.
    #
    # 불변식 (매 반복 시작 시점):  result * base^k = x^(원래 지수)
    #   - k 짝수: base^k = (base^2)^(k/2)              -> base 제곱, k 절반
    #   - k 홀수: base^k = base * (base^2)^((k-1)/2)   -> base 하나를 result 로 옮김
    #   - k = 0 이 되면 base^0 = 1 이므로 result 자체가 답
    #
    # 예) x^13
    #     k  | 이진수 | 끝 비트 | result | base (다음 반복용)
    #     13 | 1101   | 1 사용  | x^1    | x^2
    #      6 | 110    | 0 패스  | x^1    | x^4
    #      3 | 11     | 1 사용  | x^5    | x^8
    #      1 | 1      | 1 사용  | x^13   | (안 씀)
    while k > 0:
        # k % 2: 맨 끝(최하위) 비트 읽기. 이진수 문자열을 따로 만들 필요가 없다.
        if k % 2 == 1:
            result = result * base
        # 다음 자리의 동전 만들기. 자리가 하나 올라가면 동전 크기는 2배 = 제곱.
        base = base * base
        # k // 2: 이미 처리한 맨 끝 비트를 버린다 -> 다음 비트가 맨 끝으로 온다.
        # 십진수 1234 // 10 = 123 으로 끝자리를 버리는 것과 같은 원리.
        # 비트 버리기와 base 제곱은 항상 짝으로 움직여야 비트와 동전이 어긋나지 않는다.
        k = k // 2

    # 반복 횟수 = k의 비트 수 = O(log k).  단순히 x를 k-1번 곱하는 것과 비교가 안 된다.
    if negative:
        # x = 0 이면 ZeroDivisionError. 0^(-k)는 수학적으로도 정의되지 않으니 정상 동작.
        # 결과가 float 라서 아주 작은 값은 0.0 으로 언더플로될 수 있다.
        # 정확한 분수가 필요하면 fractions.Fraction(1, result) 를 쓰면 된다.
        return 1 / result
    return result


def power_mod(x, k, n):
    """x^k mod n 을 square-and-multiply 로 계산한다. 곱셈마다 mod n 으로 줄인다."""
    if n < 1:
        raise ValueError("모듈러 n은 1 이상이어야 한다")

    # 음수 지수: x^(-k) ≡ (x^-1)^k  (mod n)
    # 역원이 있어야 하므로 gcd(x, n) != 1 이면 mod_inverse 가 ValueError 를 던진다.
    if k < 0:
        x = mod_inverse(x, n)
        k = -k

    # n = 1 이면 모든 수가 0과 합동이라 답은 0이어야 한다.
    # 그냥 1로 시작하면 k = 0 일 때 1을 반환해서 틀린다.
    result = 1 % n
    base = x % n    # 음수 x, n 이상인 x를 처음에 정리

    while k > 0:
        if k % 2 == 1:
            # (a*b) mod n = ((a mod n) * (b mod n)) mod n
            # 매번 줄여도 결과는 같고, 중간값은 항상 n^2 미만으로 유지된다.
            # 줄이지 않으면 x^k 는 약 k*log2(x) 비트짜리 거대한 수가 되어
            # 지수가 2048비트 크기만 돼도 메모리에 담을 수조차 없다.
            result = (result * base) % n
        base = (base * base) % n
        k = k // 2

    # 보안 메모: 비트가 1일 때만 곱셈을 하므로 비트마다 실행 시간/전력 소모가 다르다.
    # 실제 암호 구현에서는 이 차이로 비밀 지수가 새어 나간다 (timing / side-channel 공격).
    # 그래서 실제 라이브러리는 Montgomery ladder 같은 상수 시간 방식을 쓴다.
    # 이 코드는 학습용이다.
    return result


# =============================================================================
# 6. 중국인의 나머지 정리 (CRT)
# =============================================================================
def crt(remainders, moduli):
    """x ≡ remainders[i] (mod moduli[i]) 를 모두 만족하는 유일한 x (0 <= x < M)를 반환한다.

    M = moduli 의 곱. moduli 는 서로 서로소여야 한다 (예: 서로 다른 소수).
    """
    if len(remainders) != len(moduli) or len(moduli) == 0:
        raise ValueError("remainders 와 moduli 는 길이가 같고 비어 있지 않아야 한다")

    # 모든 쌍이 서로소인지 확인한다.
    # 검사를 안 해도 아래 mod_inverse 에서 실패하긴 하지만,
    # 그 에러 메시지만으로는 원인을 알기 어려워서 명시적으로 확인한다.
    # (참고: 서로소가 아니어도 해가 있는 연립식이 있지만, 그건 일반화 CRT 범위라 다루지 않는다.)
    for i in range(len(moduli)):
        for j in range(i + 1, len(moduli)):
            if gcd(moduli[i], moduli[j]) != 1:
                raise ValueError(f"moduli {moduli[i]}와 {moduli[j]}는 서로소가 아니다")

    M = 1
    for m in moduli:
        M *= m

    # 아이디어: 각 조건마다 "스위치" e_i 를 만든다.
    #   e_i ≡ 1 (mod m_i)            자기 자리에서만 켜지고
    #   e_i ≡ 0 (mod 다른 모든 m_j)   다른 자리에서는 꺼진다
    # 그러면 x = Σ r_i * e_i 를 mod m_i 로 보면 r_i 항만 남는다.
    #
    # 스위치 만드는 법:  e_i = M_i * T_i
    #   M_i = M / m_i          다른 모든 m_j 의 배수 -> 다른 자리에서 0 (끄기)
    #   T_i = M_i^-1 mod m_i   M_i * T_i ≡ 1 (mod m_i) -> 자기 자리에서 1 (켜기)
    #   m_i 끼리 서로소라서 gcd(M_i, m_i) = 1 이고, 역원 T_i 는 항상 존재한다.
    #
    # 예) x ≡ 2 (mod 3), x ≡ 3 (mod 5), x ≡ 2 (mod 7),  M = 105
    #     m_i | r_i | M_i | M_i mod m_i | T_i | e_i | r_i * e_i
    #      3  |  2  | 35  |      2      |  2  |  70 |   140
    #      5  |  3  | 21  |      1      |  1  |  21 |    63
    #      7  |  2  | 15  |      1      |  1  |  15 |    30
    #     합 = 233 ≡ 23 (mod 105)
    #     검산: 23 = 7*3 + 2 = 4*5 + 3 = 3*7 + 2
    x = 0
    for r_i, m_i in zip(remainders, moduli):
        M_i = M // m_i                  # M은 m_i 의 배수라 항상 나누어떨어진다
        T_i = mod_inverse(M_i, m_i)
        x = (x + r_i * M_i * T_i) % M   # 중간값을 작게 유지. 음수 r_i 도 자동 정리.

    # 유일성: x, x' 가 둘 다 해라면 모든 m_i 가 x - x' 를 나눈다.
    #        m_i 끼리 서로소이므로 M 도 x - x' 를 나눈다 -> mod M 에서 같은 수.
    return x


# =============================================================================
# 7. 전부 합치기: 장난감 RSA
# =============================================================================
def rsa_generate_keys(p, q, e):
    """서로 다른 두 소수 p, q 와 공개 지수 e 로 (n, e, d)를 만든다. 학습용 장난감."""
    n = p * q
    # φ(n) = φ(p) * φ(q) = (p-1)(q-1)   (p, q가 서로 다른 소수일 때)
    # 공격자가 φ(n)을 알려면 n을 인수분해해야 한다 -> 큰 n에서는 불가능.
    phi = (p - 1) * (q - 1)

    # 공개 지수 e는 φ(n)과 서로소여야 역원 d가 존재한다 (3번).
    if gcd(e, phi) != 1:
        raise ValueError(f"e = {e}는 φ(n) = {phi}와 서로소가 아니다")

    # 비밀 지수: e * d ≡ 1 (mod φ(n))
    d = mod_inverse(e, phi)
    return n, e, d


def rsa_encrypt(m, n, e):
    """c = m^e mod n"""
    return power_mod(m, e, n)


def rsa_decrypt(c, n, d):
    """m = c^d mod n

    왜 원래 m이 나오나 (오일러 정리, gcd(m, n) = 1 인 경우):
      e*d = 1 + t*φ(n) 이므로
      c^d = m^(e*d) = m * (m^φ(n))^t ≡ m * 1^t = m  (mod n)
    """
    return power_mod(c, d, n)


def rsa_decrypt_crt(c, p, q, d):
    """CRT 로 복호화한다. 큰 mod n 계산 하나를 작은 mod p, mod q 두 개로 쪼갠 뒤 합친다.

    지수와 모듈러가 둘 다 절반 크기가 되어 보통 약 4배 빠르다.
    """
    # 페르마 소정리: p ∤ c 이면 c^(p-1) ≡ 1 (mod p)
    # 그래서 mod p 세계에서는 지수를 mod (p-1) 로 줄여도 결과가 같다.
    dp = d % (p - 1)
    dq = d % (q - 1)

    m_p = power_mod(c, dp, p)   # m mod p
    m_q = power_mod(c, dq, q)   # m mod q

    # (m mod p, m mod q) 라는 "지문"으로부터 mod pq 의 m 을 복원한다.
    return crt([m_p, m_q], [p, q])


# =============================================================================
# 데모: python3 number_theory.py
# =============================================================================
if __name__ == "__main__":
    line = "-" * 50

    print("[1, 2] 최대공약수 / 확장 유클리드")
    g, x, y = extended_gcd(72, 52)
    print(f"gcd(72, 52) = {gcd(72, 52)}")
    print(f"extended_gcd(72, 52) = {(g, x, y)}  ->  {x}*72 + {y}*52 = {x * 72 + y * 52}")
    print(f"gcd(3233, 4087) = {gcd(3233, 4087)}  (공유 소수 61이 바로 드러남)")

    print(line)
    print("[3] 모듈러 역원")
    print(f"mod_inverse(3, 7)  = {mod_inverse(3, 7)}    (3*5 = 15 ≡ 1)")
    print(f"mod_inverse(7, 40) = {mod_inverse(7, 40)}   (7*23 = 161 ≡ 1)")
    print(f"mod_inverse(-3, 7) = {mod_inverse(-3, 7)}")
    try:
        mod_inverse(52, 72)
    except ValueError as err:
        print(f"mod_inverse(52, 72) -> ValueError: {err}")

    print(line)
    print("[4] 오일러 피 함수")
    print(f"euler_phi(8)        = {euler_phi(8)}    (1, 3, 5, 7)")
    print(f"factorize(360)      = {factorize(360)}")
    print(f"euler_phi_fast(360) = {euler_phi_fast(360)}")
    print(f"euler_phi_fast(55)  = {euler_phi_fast(55)}   (= (5-1)(11-1))")

    print(line)
    print("[5] 빠른 거듭제곱")
    print(f"power(2, 10)  = {power(2, 10)}")
    print(f"power(2, -3)  = {power(2, -3)}")
    print(f"power_mod(4, 13, 497)  = {power_mod(4, 13, 497)}")
    print(f"power_mod(3, 13, 7)    = {power_mod(3, 13, 7)}")
    print(f"power_mod(2, 10**100, 10**9 + 7) = {power_mod(2, 10**100, 10**9 + 7)}")

    print(line)
    print("[6] 중국인의 나머지 정리")
    print(f"crt([2, 3, 2], [3, 5, 7])  = {crt([2, 3, 2], [3, 5, 7])}")
    print(f"crt([1, 2, 3], [5, 7, 11]) = {crt([1, 2, 3], [5, 7, 11])}")

    print(line)
    print("[7] 장난감 RSA  (p = 61, q = 53, e = 17)")
    p, q = 61, 53
    n, e, d = rsa_generate_keys(p, q, 17)
    message = 65
    cipher = rsa_encrypt(message, n, e)
    print(f"공개키 (n, e) = ({n}, {e}),  비밀키 d = {d}")
    print(f"암호화: {message}^{e} mod {n} = {cipher}")
    print(f"복호화: {cipher}^{d} mod {n} = {rsa_decrypt(cipher, n, d)}")
    print(f"CRT 복호화 = {rsa_decrypt_crt(cipher, p, q, d)}")
