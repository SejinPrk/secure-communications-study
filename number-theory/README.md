# Number Theory for Cryptography

RSA를 이해하는 데 필요한 정수론 알고리즘을 파이썬으로 직접 구현했다.

- 모든 알고리즘은 **재귀 없이 반복문**으로 구현 (이유: [theory.md 8절](docs/theory.md#8-구현-원칙))
- 코드 주석과 이론 노트는 한국어
- 외부 라이브러리 없음 (Python 3.8 이상)

## 구성

```
number-theory/
├── number_theory.py        구현 + 자세한 주석 + 데모
├── test_number_theory.py   테스트
└── docs/
    └── theory.md           이론 정리 (증명, 손계산 예시, 암호 활용)
```

## 실행

```bash
cd number-theory
python3 number_theory.py         # 데모 출력
python3 test_number_theory.py    # 테스트 (pytest 없이)
pytest                           # pytest 가 설치돼 있다면
```

## 구현한 것

| 함수 | 내용 | 복잡도 |
|---|---|---|
| `gcd(a, b)` | 유클리드 알고리즘 | O(log min(a, b)) |
| `extended_gcd(a, b)` | 확장 유클리드, `x·a + y·b = gcd` | O(log min(a, b)) |
| `mod_inverse(a, n)` | `a·x ≡ 1 (mod n)` | O(log n) |
| `euler_phi(n)` | 오일러 피 함수, 정의대로 세기 | O(n log n) |
| `factorize(n)` | 시행 나눗셈 소인수분해 | O(√n) |
| `euler_phi_fast(n)` | 오일러 피 함수, 곱 공식 | O(√n) |
| `power(x, k)` | square-and-multiply 거듭제곱 | O(log k) 곱셈 |
| `power_mod(x, k, n)` | 모듈러 거듭제곱 (음수 지수 포함) | O(log k) 곱셈 |
| `crt(remainders, moduli)` | 중국인의 나머지 정리 | |
| `rsa_generate_keys`, `rsa_encrypt`, `rsa_decrypt`, `rsa_decrypt_crt` | 위 도구를 조합한 장난감 RSA | |

## 데모 출력 (일부)

```
[7] 장난감 RSA  (p = 61, q = 53, e = 17)
공개키 (n, e) = (3233, 17),  비밀키 d = 2753
암호화: 65^17 mod 3233 = 2790
복호화: 2790^2753 mod 3233 = 65
CRT 복호화 = 65
```

## 주의

학습용 코드다. 실제 암호에 쓰면 안 된다.
- 키 크기가 장난감 수준이다.
- 패딩(OAEP 등)이 없다.
- `power_mod`가 상수 시간이 아니라 부채널 공격에 취약하다.
