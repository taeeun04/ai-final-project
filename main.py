# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv

import config

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = abs(int(원값))
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값]을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]  # 합계, 건수, 최댓값
        결과[분류][0] += 값
        결과[분류][1] += 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과

def 표_찍기(제목, 표, 단위=""):
    """분류별 숫자 하나를 큰 값부터 줄 세워 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 월별_비교표(남김, 단위=""):
    """분류별 월간 합계를 비교표로 출력한다."""
    월별합계 = {}
    분류들 = set()

    for 날짜, 분류, 값 in 남김:
        월 = 날짜[:7]
        분류들.add(분류)
        if 월 not in 월별합계:
            월별합계[월] = {}
        월별합계[월][분류] = 월별합계[월].get(분류, 0) + 값

    print()
    print("[월별 분류 합계 비교]")
    if not 월별합계:
        print("  비교할 행이 없습니다")
        return

    월들 = sorted(월별합계)
    분류들 = sorted(분류들)
    print("  %-12s %s" % ("분류", " ".join("%10s" % 월 for 월 in 월들)))

    for 분류 in 분류들:
        값들 = [
            format(월별합계[월].get(분류, 0), ",")
            for 월 in 월들
        ]
        print("  %-12s %s" % (분류, " ".join("%10s" % 값 for 값 in 값들)))

    월별전체 = [
        format(sum(월별합계[월].values()), ",")
        for 월 in 월들
    ]
    print("  %-12s %s" % ("전체", " ".join("%10s" % 값 for 값 in 월별전체)))
    if 단위:
        print("  단위: %s" % 단위)


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    묶음 = 묶기(남김)
    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 설정["단위"])
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 설정["단위"])
    월별_비교표(남김, 설정["단위"])
    print()
    그래프({k: v[0] for k, v in 묶음.items()})

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 설정["단위"]))
    else:
        print("전체 평균: 분석할 행이 없습니다")

def 그래프(합계, 경로="결과.png"):
    """분류별 합계를 막대그래프로 그려 PNG 파일로 저장한다."""
    분류들 = sorted(합계, key=lambda k: -합계[k])
    값들 = [합계[분류] for 분류 in 분류들]

    plt.figure(figsize=(10, 6))
    plt.bar(분류들, 값들)
    plt.title("분류별 합계")
    plt.xlabel("분류")
    plt.ylabel("합계")
    plt.savefig(경로)
    print("그래프를 %s 로 저장했습니다." % 경로)

def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()
