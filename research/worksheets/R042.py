"""R042 用。座標は前方が x 正、左が y 正。全入力の単位は mm。"""
import argparse
from math import hypot, isfinite, isclose


def evaluate(a, b, c, error):
    if error < 0 or not all(map(isfinite, (*a, *b, *c, error))):
        raise ValueError("有限の座標と非負の誤差を指定してください")
    ux, uy = b[0] - a[0], b[1] - a[1]
    vx, vy = c[0] - b[0], c[1] - b[1]
    p, q, length = hypot(ux, uy), hypot(vx, vy), hypot(c[0]-a[0], c[1]-a[1])
    d = ux * vy - uy * vx
    t = 2 * error
    bound = t * (p + q) + t*t
    if not all(map(isfinite, (p, q, length, d, bound))):
        raise ValueError("計算範囲を超えました")
    result = {"D_mm2": d, "E_mm2": bound, "向き": "保留"}
    if min(p, q, length) <= t or abs(d) <= bound or isclose(abs(d), bound):
        return result
    result["向き"] = "左" if d > 0 else "右"
    result["半径_mm"] = p*q*length/(2*abs(d))
    result["下限_mm"] = (p-t)*(q-t)*(length-t)/(2*(abs(d)+bound))
    result["上限_mm"] = (p+t)*(q+t)*(length+t)/(2*(abs(d)-bound))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("values", type=float, nargs=7, help="Ax Ay Bx By Cx Cy 誤差半径")
    ax, ay, bx, by, cx, cy, e = parser.parse_args().values
    try:
        for key, value in evaluate((ax, ay), (bx, by), (cx, cy), e).items():
            print(key, value)
    except ValueError as exc:
        parser.error(str(exc))
