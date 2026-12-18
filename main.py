# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys
from datetime import datetime

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꿈."""
    남김 = []
    버림 = {
        "수치가 비어 있음": 0,
        "숫자가 아님": 0,
        "범위 밖": 0,
        "날짜가 올바르지 않음": 0,
    }

    for 행 in 행들:
        분류 = 행[설정["분류열"]].strip().replace(" ", "")
        분류 = {
            "English": "영어",
            "Math": "수학",
            "Programming": "프로그래밍",
        }.get(분류, 분류)
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", ""))
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        날짜 = 행[설정["날짜열"]]
        try:
            날짜값 = datetime.strptime(날짜, "%Y-%m-%d")
        except (TypeError, ValueError):
            버림["날짜가 올바르지 않음"] += 1
            continue

        if 날짜값.strftime("%Y-%m-%d") != 날짜:
            버림["날짜가 올바르지 않음"] += 1
            continue

        남김.append((날짜, 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]
        결과[분류][0] += 값
        결과[분류][1] += 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과


def 표_찍기(제목, 표, 단위):
    """분류별 숫자 하나를 큰 값부터 줄 세워 찍는다."""
    print()
    print(제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    결과 = 묶기(남김)

    합계표 = {}
    건수표 = {}
    최댓값표 = {}
    for 분류, 통계 in 결과.items():
        합계표[분류] = 통계[0]
        건수표[분류] = 통계[1]
        최댓값표[분류] = 통계[2]

    표_찍기("[분류별 합계]", 합계표, 단위)
    표_찍기("[분류별 건수]", 건수표, "건")
    표_찍기("[분류별 최댓값]", 최댓값표, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 통계 in 결과.values():
            전체합 += 통계[0]
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 기간별_합계(남김, 기간단위):
    """주 또는 월별로 분류 합계를 계산한다."""
    if 기간단위 not in ("주", "월"):
        raise ValueError("기간단위는 '주' 또는 '월'이어야 합니다")

    결과 = {}
    for 날짜, 분류, 값 in 남김:
        날짜값 = datetime.strptime(날짜, "%Y-%m-%d")
        if 기간단위 == "주":
            연도, 주차, _ = 날짜값.isocalendar()
            기간 = "%d-W%02d" % (연도, 주차)
        else:
            기간 = 날짜값.strftime("%Y-%m")

        if 기간 not in 결과:
            결과[기간] = {}
        결과[기간][분류] = 결과[기간].get(분류, 0) + 값

    return 결과


def 기간별_출력(남김, 기간단위, 단위):
    """주 또는 월별 분류 합계를 화면에 출력한다."""
    결과 = 기간별_합계(남김, 기간단위)
    print()
    print("[%s별 분류 합계]" % 기간단위)
    for 기간 in sorted(결과):
        print("  %s" % 기간)
        for 분류 in sorted(결과[기간], key=lambda 항목: -결과[기간][항목]):
            print("    %-12s %10s %s" % (
                분류, format(결과[기간][분류], ","), 단위))


def 내보내기(합계, 경로="결과.csv"):
    """분류별 합계를 새 CSV 파일로 저장한다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as 파일:
        쓰기 = csv.writer(파일)
        쓰기.writerow(["분류", "합계"])
        for 분류, 값 in sorted(합계.items(), key=lambda 항목: -항목[1]):
            쓰기.writerow([분류, 값])


def 설정_고르기(인자=None):
    """명령행 인자 또는 config.py의 기본 도메인 설정을 돌려준다."""
    인자들 = sys.argv[1:] if 인자 is None else [인자]
    if len(인자들) > 1:
        raise SystemExit("사용법: python main.py [도메인]")

    이름 = 인자들[0] if 인자들 else config.사용할_도메인
    if 이름 not in config.DOMAINS:
        가능한_도메인 = ", ".join(config.DOMAINS)
        raise SystemExit(
            "알 수 없는 도메인 '%s'. 가능한 도메인: %s"
            % (이름, 가능한_도메인))
    return config.DOMAINS[이름]


def main():
    설정 = 설정_고르기()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    기간별_출력(남김, "주", 설정["단위"])
    기간별_출력(남김, "월", 설정["단위"])

    합계 = {분류: 통계[0] for 분류, 통계 in 묶기(남김).items()}
    내보내기(합계)
    print("\n합계 CSV 저장: 결과.csv")


if __name__ == "__main__":
    main()

