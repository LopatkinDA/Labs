"""Вариант 7. Запуск: python ellipse_results.py. Зависимость: reportlab.

По умолчанию PDF с графиками и расчётами сохраняется рядом со скриптом.
"""
import argparse
import os
from math import cos, sin, sqrt, hypot, pi, isclose
from pathlib import Path


from reportlab.graphics.shapes import Drawing, Line, Circle, PolyLine, String
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak, Table, TableStyle

A, B = 3, 2
CENTER = (2, 1)
ECCENTRICITIES = (0.1, 0.5, 0.9)
PALETTE = ("#15649f", "#20815a", "#a34c1b")


def point(t, a, b, center=(0, 0)):
    return center[0] + a*cos(t), center[1] + b*sin(t)


def arc_length(a, b, start=0, stop=pi/2, panels=1024):
    if panels < 2 or panels % 2:
        raise ValueError("Для метода Симпсона нужно положительное чётное число интервалов")
    step = (stop-start)/panels

    def speed(t):
        return hypot(a*sin(t), b*cos(t))

    weighted = sum((4 if i % 2 else 2)*speed(start+i*step) for i in range(1, panels))
    return step*(speed(start)+weighted+speed(stop))/3


def minor_axis(e):
    return A*sqrt(1-e*e)


def axes(bounds, ticks, x_label, y_label, equal_units=False):
    x_min, x_max, y_min, y_max = bounds
    width, height = 385, 175
    left, bottom = 54, 35
    if equal_units:
        width = height*(x_max-x_min)/(y_max-y_min)
        left = (455-width)/2
    drawing = Drawing(455, 245)

    def xy(x, y):
        return left+width*(x-x_min)/(x_max-x_min), bottom+height*(y-y_min)/(y_max-y_min)

    grid = colors.HexColor("#dde5ec")
    for x in ticks[0]:
        xx, _ = xy(x, y_min)
        drawing.add(Line(xx,bottom,xx,bottom+height,strokeColor=grid))
        drawing.add(String(xx,21,f"{x:g}",textAnchor="middle",fontName="Body",fontSize=9))
    for y in ticks[1]:
        _, yy = xy(x_min,y)
        drawing.add(Line(left,yy,left+width,yy,strokeColor=grid))
        drawing.add(String(left-7,yy-3,f"{y:g}",textAnchor="end",fontName="Body",fontSize=9))
    drawing.add(Line(left,bottom,left+width,bottom))
    drawing.add(Line(left,bottom,left,bottom+height))
    drawing.add(String(left+width/2,5,x_label,textAnchor="middle",fontName="Body",fontSize=10))
    drawing.add(String(left,221,y_label,fontName="Body",fontSize=10))
    return drawing, xy


def ellipse_curve(drawing, xy, a, b, center, color):
    samples = [xy(*point(2*pi*i/360,a,b,center)) for i in range(361)]
    drawing.add(PolyLine(samples,strokeColor=colors.HexColor(color),strokeWidth=1.8))


def main_ellipse():
    drawing, xy = axes((-2,6,-2,4),(range(-2,7),range(-2,5)),"x","y",True)
    drawing.add(Line(*xy(-2,0),*xy(6,0),strokeColor=colors.grey))
    drawing.add(Line(*xy(0,-2),*xy(0,4),strokeColor=colors.grey))
    ellipse_curve(drawing,xy,A,B,CENTER,PALETTE[0])
    c = sqrt(A*A-B*B)
    for x,y,label in ((2,1,"O"),(2-c,1,"F1"),(2+c,1,"F2")):
        xx,yy = xy(x,y)
        drawing.add(Circle(xx,yy,3,fillColor=colors.HexColor(PALETTE[2]),strokeColor=None))
        drawing.add(String(xx+4,yy+6,label,fontName="Body",fontSize=10))
    for x,y in intercepts():
        drawing.add(Circle(*xy(x,y),2.7,fillColor=colors.HexColor(PALETTE[1]),strokeColor=None))
    return drawing


def family():
    drawing, xy = axes((-4,4,-3.5,3.5),(range(-4,5),range(-3,4)),"X","Y",True)
    for i,(e,color) in enumerate(zip(ECCENTRICITIES,PALETTE)):
        ellipse_curve(drawing,xy,A,minor_axis(e),(0,0),color)
        x = 170+i*65
        drawing.add(Line(x,232,x+12,232,strokeColor=colors.HexColor(color),strokeWidth=2))
        drawing.add(String(x+16,229,f"e={e:g}",fontName="Body",fontSize=9))
    return drawing


def arc_graph():
    drawing, xy = axes((0,1,3,4.8),((0,.2,.4,.6,.8,1),(3,3.5,4,4.5)),
                       "Эксцентриситет e","Четверть пути, условные единицы")
    points = [xy(e/100,arc_length(A,minor_axis(e/100))) for e in range(100)]
    points.append(xy(1,A))
    drawing.add(PolyLine(points,strokeColor=colors.HexColor(PALETTE[0]),strokeWidth=1.8))
    for e,color in zip(ECCENTRICITIES,PALETTE):
        drawing.add(Circle(*xy(e,arc_length(A,minor_axis(e))),3,fillColor=colors.HexColor(color),strokeColor=None))
    return drawing


def intercepts():
    return ((2-3*sqrt(3)/2,0),(2+3*sqrt(3)/2,0),(0,1-2*sqrt(5)/3),(0,1+2*sqrt(5)/3))


def report(path, fonts):
    pdfmetrics.registerFont(TTFont("Body", str(fonts/"arial.ttf")))
    pdfmetrics.registerFont(TTFont("Bold", str(fonts/"arialbd.ttf")))
    heading = ParagraphStyle("Heading", fontName="Bold", fontSize=17, leading=21, spaceAfter=12)
    body = ParagraphStyle("Body", fontName="Body", fontSize=11, leading=15, spaceAfter=7)
    c = sqrt(A*A-B*B)
    x, y = CENTER
    quarter = arc_length(A, B)
    table = [["e", "Малая полуось", "Длина четверти", "Полная длина"]]
    for e in ECCENTRICITIES:
        b = minor_axis(e)
        length = arc_length(A, b)
        table.append([f"{e:.1f}", f"{b:.6f}", f"{length:.6f}", f"{4*length:.6f}"])

    results = Table(table, colWidths=(52, 126, 126, 126))
    results.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "Body"),
        ("FONTNAME", (0, 0), (-1, 0), "Bold"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde5ec")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    crossings = ", ".join(f"({px:.6f}; {py:.6f})" for px, py in intercepts())
    story = [
        Paragraph("Вариант 7. Результаты расчёта", heading),
        Paragraph(f"Центр ({x}; {y}). Полуоси a={A}, b={B}. Эксцентриситет e={c/A:.6f}.", body),
        Paragraph(f"Фокусы ({x-c:.6f}; {y}) и ({x+c:.6f}; {y}).", body),
        Paragraph(f"Пересечения с осями: {crossings}.", body),
        Paragraph(f"Длина четверти: {quarter:.6f}. Полная длина: {4*quarter:.6f}.", body),
        main_ellipse(),
        Paragraph("Эллипсы с разным эксцентриситетом", heading),
        family(),
        PageBreak(),
        Paragraph("Длина дуги при фиксированной полуоси a=3", heading),
        results,
        arc_graph(),
    ]
    SimpleDocTemplate(str(path), title="Вариант 7. Результаты расчёта",
                      leftMargin=65, rightMargin=65, topMargin=42, bottomMargin=40).build(story)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonts",type=Path,default=Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts")
    parser.add_argument("--output",type=Path,default=Path(__file__).with_suffix(".pdf"))
    args = parser.parse_args()
    c = sqrt(A*A-B*B)
    print(f"center={CENTER}; a={A}; b={B}; c={c:.6f}; e={c/A:.6f}")
    print("Axis intersections:",[(round(x,6),round(y,6)) for x,y in intercepts()])
    for x,y in intercepts():
        assert isclose(4*x*x+9*y*y-16*x-18*y-11,0,abs_tol=1e-12)
    for i in range(37):
        x,y = point(i*pi/18,A,B)
        assert isclose(hypot(x-c,y)+hypot(x+c,y),2*A,abs_tol=1e-12)
    assert isclose(arc_length(A,A),A*pi/2,abs_tol=1e-12)
    print(f"Original: quarter={arc_length(A,B):.6f}; perimeter={4*arc_length(A,B):.6f}")
    for e in ECCENTRICITIES:
        b = minor_axis(e)
        length = arc_length(A,b)
        assert isclose(length,arc_length(A,b,panels=512),rel_tol=1e-9)
        print(f"e={e:g}; b={b:.6f}; quarter={length:.6f}; perimeter={4*length:.6f}; R_min={b*b/A:.6f}")
    report(args.output,args.fonts)


if __name__ == "__main__":
    main()
