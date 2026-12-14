import math
from decimal import Decimal, localcontext
from pathlib import Path

START_USERS = 10_000


def factor(n, rate=1.0):
    return math.exp(n * math.log1p(rate / n))


def threshold():
    """Ищем первый пересчёт, при котором до предела меньше 10 пользователей."""
    with localcontext() as ctx:
        ctx.prec = 45
        limit = START_USERS * Decimal(1).exp()

        def gap(n):
            audience = START_USERS * (1 + Decimal(1) / n) ** n
            return limit - audience

        n = 1
        while gap(n) >= 10:
            n += 1
        return n, gap(n - 1), gap(n)


def draw_chart(title, x_label, y_label, x_max, y_min, y_max, series):
    """Рисует график в SVG, который браузер показывает внутри HTML."""
    left, top, width, height = 88, 42, 600, 240

    def x_pixel(x):
        return left + width * x / x_max

    def y_pixel(y):
        return top + height * (y_max - y) / (y_max - y_min)

    parts = ['<svg viewBox="0 0 720 380" role="img">', f"<title>{title}</title>"]
    parts.append(f'<text x="{left}" y="25">{y_label}</text>')
    for i in range(6):
        y = y_min + (y_max - y_min) * i / 5
        py = y_pixel(y)
        parts.append(f'<path d="M {left} {py} h {width}" stroke="#d8e0ea"/>')
        parts.append(f'<text x="{left - 8}" y="{py + 4}" text-anchor="end">{y:g}</text>')
    for i in range(5):
        x = x_max * i / 4
        parts.append(f'<text x="{x_pixel(x)}" y="302" text-anchor="middle">{x:g}</text>')
    parts.append(f'<path d="M {left} {top} v {height} h {width}" fill="none" stroke="#334155"/>')
    parts.append(f'<text x="388" y="326" text-anchor="middle">{x_label}</text>')

    for i, (label, color, points) in enumerate(series):
        coords = " ".join(f"{x_pixel(x):.2f},{y_pixel(y):.2f}" for x, y in points)
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        x = left + 150 * i
        parts.append(f'<path d="M {x} 351 h 18" stroke="{color}" stroke-width="3"/>')
        parts.append(f'<text x="{x + 24}" y="355">{label}</text>')
    return "".join(parts) + "</svg>"


def save_graphs():
    """Строит приближение к e и рост аудитории в течение года."""
    convergence = draw_chart(
        "Приближение к e", "Число пересчётов n", "Множитель роста", 100, 2, 3,
        [("(1 + 1/n)ⁿ", "#1659a5", [(n, factor(n)) for n in range(1, 101)]),
         ("Предел e", "#b44117", [(0, math.e), (100, math.e)])],
    )

    growth = []
    for periods, color in [(1, "#1659a5"), (4, "#b44117"), (12, "#1c7d56")]:
        multiplier = 1 + 1 / periods
        points = [(0, START_USERS)]
        for k in range(1, periods + 1):
            time = k / periods
            points.append((time, START_USERS * multiplier ** (k - 1)))
            points.append((time, START_USERS * multiplier ** k))
        growth.append((f"n = {periods}", color, points))
    continuous = [(t / 100, START_USERS * math.exp(t / 100)) for t in range(101)]
    growth.append(("Непрерывно", "#742ca0", continuous))
    audience = draw_chart(
        "Рост аудитории за год", "Доля года", "Пользователи",
        1, START_USERS, 30_000, growth,
    )

    output = Path(__file__).with_name("project5_graphs.html")
    output.write_text(
        '<!doctype html><html lang="ru"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Графики — вариант 5</title>'
        '<style>body{max-width:760px;margin:32px auto;padding:0 16px;'
        'font:16px system-ui;color:#172334}svg{display:block;width:100%;'
        'font-size:13px;border:1px solid #d8e0ea}h2{font-size:20px;margin-top:28px}</style>'
        '<h1>Число e и рост аудитории</h1>'
        '<h2>Приближение множителя к e</h2>' + convergence +
        '<h2>Рост аудитории за год</h2>' + audience + '</html>',
        encoding="utf-8",
    )
    return output


for n in (1, 12, 365, 8760):
    print(n, "пересчётов:", round(START_USERS * factor(n), 2))
print("Предел:", round(START_USERS * math.e, 2))

n, before, after = threshold()
print("Минимальное n:", n)
print("Разница при", n - 1, "пересчётах:", round(before, 5))
print("Разница при", n, "пересчётах:", round(after, 5))

for rate in (0.5, 2):
    print("Темп", rate, "-> аудитория:", round(START_USERS * math.exp(rate), 2))

print("k | Прямая формула | Через log1p")
for k in range(1, 18):
    n = 10 ** k
    print(k, round((1 + 1 / n) ** n, 12), round(factor(n), 12))

print("Графики сохранены:", save_graphs())
