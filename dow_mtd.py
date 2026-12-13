"""Create an Excel model from a synthetic series or a local two-column workbook."""
import argparse
from datetime import date, datetime, timedelta
from math import isfinite
from random import Random

import xlsxwriter
from openpyxl import load_workbook


def prices(path):
    if path:
        sheet = load_workbook(path, data_only=True, read_only=True).active
        for day, close in sheet.iter_rows(min_row=2, max_col=2, values_only=True):
            if day is None and close is None:
                continue
            if isinstance(day, str):
                day = datetime.strptime(day, "%d %b %Y")
            if isinstance(day, datetime):
                day = day.date()
            yield day, float(close)
    else:
        rng = Random(47)
        day, close = date(2024, 1, 1), 300
        for _ in range(730):
            if day.weekday() < 5:
                close *= 1 + rng.gauss(.0003, .009)
                yield day, close
            day += timedelta(days=1)


def build(path=None):
    data = list(prices(path))
    if len(data) < 2:
        raise ValueError("Provide at least two observations")
    for i, (day, price) in enumerate(data):
        if not isinstance(day, date) or not isfinite(price) or price <= 0:
            raise ValueError(f"Invalid date or close at observation {i+1}")
        if i and day <= data[i-1][0]:
            raise ValueError("Dates must be unique and increasing")

    name = "local" if path else "synthetic"
    with xlsxwriter.Workbook(f"dow_{name}.xlsx") as book:
        sheet = book.add_worksheet("Model")
        head = book.add_format(dict(bg_color="#153354", font_color="white", bold=True))
        formats = [book.add_format({"num_format": x}) for x in
                   ["dd mmm yyyy", "0.00", "0.00%;[Red](0.00%)", "$#,##0.00"]]
        sheet.freeze_panes(1, 2)
        sheet.set_column("A:I", 16)
        sheet.write_row("A1", ["Date", "Close", "Daily", "5x daily", "MTD sum",
                               "Strategy", "Balance", "Peak", "Drawdown"], head)
        sheet.write("K1", f"{name.upper()} DATA | Hypothetical gross model", head)
        sheet.set_column("K:K", 48)
        balance = peak = 5000
        signal = 0
        for i, (day, price) in enumerate(data):
            r = i + 2
            p = r - 1
            sheet.write_datetime(f"A{r}", day, formats[0])
            sheet.write_number(f"B{r}", price, formats[1])
            if not i:
                sheet.write_number("G2", balance, formats[3])
                sheet.write_formula("H2", "=G2", formats[3], peak)
                continue
            prev, old = data[i-1]
            ret = price / old - 1
            pnl = 5 * ret if signal > 0 else 0
            signal = ret + (signal if (day.year, day.month) == (prev.year, prev.month) else 0)
            balance *= 1 + pnl
            peak = max(peak, balance)
            formulas = [
                (f"=B{r}/B{p}-1", ret),
                (f"=5*C{r}", 5*ret),
                (f"=IF(EOMONTH(A{r},0)=EOMONTH(A{p},0),E{p}+C{r},C{r})", signal),
                (f"=IF(E{p}>0,D{r},0)", pnl),
                (f"=G{p}*(1+F{r})", balance),
                (f"=MAX(H{p},G{r})", peak),
                (f"=G{r}/H{r}-1", balance/peak-1)]
            for col, (formula, value) in enumerate(formulas, 2):
                sheet.write_formula(r-1, col, formula, formats[3 if col in (6, 7) else 2], value)
        for col, anchor, title, color in [(6, "K3", "Gross balance ($)", "#157E78"),
                                          (8, "K20", "Drawdown", "#B64B35")]:
            chart = book.add_chart({"type": "line"})
            chart.add_series({"categories": ["Model", 1, 0, len(data), 0],
                              "values": ["Model", 1, col, len(data), col],
                              "line": {"color": color, "width": 1.5}})
            chart.set_title({"name": title})
            chart.set_x_axis({"date_axis": True, "num_format": "mmm yy"})
            chart.set_legend({"none": True})
            chart.set_size({"width": 600, "height": 300})
            sheet.insert_chart(anchor, chart)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", nargs="?", help="Local XLSX with dates and closes in A:B")
    build(parser.parse_args().source)
