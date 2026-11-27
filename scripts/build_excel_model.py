# Builds the client model workbook (CVX_model.xlsx) from the same inputs as the Python scripts.
# Every output cell is a formula, so changing an input re-prices everything.
import os, sys, io, contextlib
import numpy as np, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import fair_value_target_scenarios as m
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'results', 'CVX_model.xlsx')
BLUE, BLACK, GREEN = Font(name='Arial', color='0000FF'), Font(name='Arial'), Font(name='Arial', color='008000')
BOLD = Font(name='Arial', bold=True); YELLOW = PatternFill('solid', fgColor='FFFF00')
wb = Workbook()
inp = wb.active; inp.title = 'Inputs'
def put(ws, cell, v, font=BLACK, fmt=None, fill=None):
    ws[cell] = v; ws[cell].font = font
    if fmt: ws[cell].number_format = fmt
    if fill: ws[cell].fill = fill
put(inp, 'A1', 'Chevron (CVX) model: inputs. Blue = hardcoded input, yellow = key assumption you can change.', BOLD)
rows = [
 ('Share price, 25 Nov 2026 ($)', 210.95, '$#,##0.00', 'Seeking Alpha close'),
 ('Shares outstanding (m)', 1965.42, '#,##0.00', '10-Q cover, 30 Sep 2026'),
 ('Dividend, next 12 months ($/share)', 7.12, '$#,##0.00', '4 x $1.78'),
 ('Discount rate (cost of equity)', 0.07, '0.00%', "Base 7.00% = Chevron's own 2016-2025 median implied cost of equity; 6.26% price-implied; 7.68% CAPM"),
 ('Terminal growth', 0.01, '0.0%', 'Assumption'),
 ('Yield used for the 2028 cross-check', 0.059, '0.0%', 'Chevron 2025 free cash flow yield'),
 ("Include Chevron's growth plan (1 = yes)", 0, '0', 'Ramp to $5.7bn of extra 2030 free cash at $70 Brent'),
 ('Cash fit: constant ($bn/qtr)', float(m.co[0]), '0.0000', 'Operating cash ex-working capital on EIA spot Brent, 2023Q1-2026Q3'),
 ('Cash fit: per $1 Brent ($bn/qtr)', float(m.co[1]), '0.0000', 'same'),
 ('Cash fit: per $1 crack ($bn/qtr)', float(m.co[2]), '0.0000', 'same'),
 ('Cash fit: post-Hess ($bn/qtr)', float(m.co[3]), '0.0000', 'same'),
 ('Capex at or below $70 Brent ($bn)', 18.0, '0.0', 'Chevron 2026-2030 range $18-21bn'),
 ('Capex at or above $90 Brent ($bn)', 21.0, '0.0', 'same'),
 ('Downstream capex ($bn)', 1.0, '0.0', '2026 budget'),
 ('Upstream volume growth to 2030', 0.025, '0.0%', 'Chevron guides 2-3%'),
 ('Dec 2028 Brent future ($)', 72.12, '$0.00', 'CME settlement 25 Nov 2026'),
]
for i, (lab, v, fmt, src) in enumerate(rows, start=3):
    put(inp, f'A{i}', lab); put(inp, f'B{i}', v, BLUE, fmt, YELLOW if i in (6, 9) else None); put(inp, f'C{i}', src)
N = {lab: f'Inputs!$B${i}' for i, (lab, *_ ) in enumerate(rows, start=3)}
PX, SH, DIV, R, G, Y59, PLAN = [N[r[0]] for r in rows[:7]]
C0, C1, C2, C3, CXL, CXH, CXD, VG, DEC28 = [N[r[0]] for r in rows[7:16]]
put(inp, 'A21', 'Year', BOLD); put(inp, 'B21', 'Brent strip ($)', BOLD); put(inp, 'C21', 'NY 2-1-1 crack ($)', BOLD); put(inp, 'D21', 'Plan uplift ($bn)', BOLD)
for j, y in enumerate(m.YEARS):
    r_ = 22 + j
    put(inp, f'A{r_}', str(y)); put(inp, f'B{r_}', m.STRIP[y], BLUE, '$0.00'); put(inp, f'C{r_}', m.CRACK[y], BLUE, '$0.00'); put(inp, f'D{r_}', float(m.uplift[y]), BLUE, '0.00')
put(inp, 'A26', 'Strip: CME settlements 25 Nov 2026. Crack 2027-28 from CME settlements (Valero work), 2029-30 my assumption.')
dv = DataValidation(type='list', formula1='"0.0626,0.07,0.0768"', allow_blank=False); inp.add_data_validation(dv); dv.add('B6')
inp.column_dimensions['A'].width = 42; inp.column_dimensions['C'].width = 70; inp.column_dimensions['B'].width = 14

def fcf_expr(B, C, vol, upl):
    capex = f'({CXL}+({CXH}-{CXL})*MIN(MAX(({B}-70)/20,0),1))'
    return f'(4*({C0}+{C1}*{B}+{C3})*{vol}+4*{C2}*{C}-{capex}+{PLAN}*{upl})'

# Fair value sheet (DCF from 2027 at the strip)
fv = wb.create_sheet('FairValue')
put(fv, 'A1', 'Fair value at the CME strip', BOLD)
for k, h in enumerate(['Year', 'Brent', 'Crack', 'Volume factor', 'Free cash flow ($bn)', 'Discount factor', 'PV ($bn)']):
    put(fv, f'{"ABCDEFG"[k]}3', h, BOLD)
for j, y in enumerate(m.YEARS):
    r_ = 4 + j
    put(fv, f'A{r_}', f'=Inputs!A{22+j}', GREEN); put(fv, f'B{r_}', f'=Inputs!B{22+j}', GREEN, '$0.00'); put(fv, f'C{r_}', f'=Inputs!C{22+j}', GREEN, '$0.00')
    put(fv, f'D{r_}', f'=(1+{VG})^{j+1}', BLACK, '0.000')
    put(fv, f'E{r_}', '=' + fcf_expr(f'B{r_}', f'C{r_}', f'D{r_}', f'Inputs!D{22+j}'), BLACK, '0.0')
    put(fv, f'F{r_}', f'=1/(1+{R})^{j+1}', BLACK, '0.0000'); put(fv, f'G{r_}', f'=E{r_}*F{r_}', BLACK, '0.0')
put(fv, 'A9', 'Terminal value PV ($bn)'); put(fv, 'G9', f'=E7*(1+{G})/({R}-{G})*F7', BLACK, '0.0')
put(fv, 'A10', 'Equity value ($bn)', BOLD); put(fv, 'G10', '=SUM(G4:G7)+G9', BOLD, '0.0')
put(fv, 'A11', 'Fair value per share ($)', BOLD); put(fv, 'G11', f'=G10/{SH}*1000', BOLD, '$0.00')
put(fv, 'A12', 'vs price'); put(fv, 'G12', f'=G11/{PX}-1', BLACK, '0.0%')
fv.column_dimensions['A'].width = 30

# Target sheet: options-weighted 12-month target
cdf = pd.read_csv(os.path.join(HERE, '..', 'results', 'options_implied_cdf_dec2028.csv'))
tg = wb.create_sheet('Target')
put(tg, 'A1', "12-month target, weighted by CME options odds on Dec 2028 Brent (risk-neutral)", BOLD)
heads = ['Dec 2028 Brent', 'CDF', 'Probability', 'Shift', 'B2028', 'B2029', 'B2030', 'FCF 2028', 'FCF 2029', 'FCF 2030', 'DCF from 2028 ($/sh)', '2028 yield value ($/sh)', 'Target ($/sh)', 'Prob x target']
cols = 'ABCDEFGHIJKLMN'
for k, h in enumerate(heads): put(tg, f'{cols[k]}5', h, BOLD)
first = 6; last = first + len(cdf) - 1
for i, (b, c) in enumerate(zip(cdf.brent, cdf.cdf)):
    r_ = first + i
    put(tg, f'A{r_}', float(b), BLUE, '0'); put(tg, f'B{r_}', float(c), BLUE, '0.00000')
    put(tg, f'C{r_}', f'=B{r_}' if i == 0 else (f'=1-B{r_-1}' if r_ == last else f'=B{r_}-B{r_-1}'), BLACK, '0.0000')
    put(tg, f'D{r_}', f'=A{r_}-{DEC28}', BLACK, '0.00')
    for k, (col, yr) in enumerate([('E', 2028), ('F', 2029), ('G', 2030)]):
        put(tg, f'{col}{r_}', f'=MAX(Inputs!B{22+k+1}+D{r_},1)', BLACK, '0.00')
    for k, (col, src, yr) in enumerate([('H', 'E', 2028), ('I', 'F', 2029), ('J', 'G', 2030)]):
        put(tg, f'{col}{r_}', '=' + fcf_expr(f'{src}{r_}', f'Inputs!C{23+k}', f'(1+{VG})^{yr-2026}', f'Inputs!D{23+k}'), BLACK, '0.0')
    put(tg, f'K{r_}', f'=(H{r_}/(1+{R})+I{r_}/(1+{R})^2+J{r_}/(1+{R})^3+J{r_}*(1+{G})/({R}-{G})/(1+{R})^3)/{SH}*1000', BLACK, '0.00')
    put(tg, f'L{r_}', f'=H{r_}/{Y59}/{SH}*1000', BLACK, '0.00')
    put(tg, f'M{r_}', f'=MAX((K{r_}+L{r_})/2,0)', BLACK, '0.00'); put(tg, f'N{r_}', f'=C{r_}*M{r_}', BLACK, '0.00')
put(tg, 'A2', '12-month target ($)', BOLD); put(tg, 'C2', f'=SUM(N{first}:N{last})', BOLD, '$0.00', YELLOW)
put(tg, 'A3', 'Return with dividend', BOLD); put(tg, 'C3', f'=(C2+{DIV})/{PX}-1', BOLD, '0.0%')
put(tg, 'E2', 'Rating (SELL below cost of equity - 5 pts, BUY above + 5 pts)', BOLD)
put(tg, 'E3', f'=IF(C3<{R}-0.05,"SELL",IF(C3>{R}+0.05,"BUY","HOLD"))', BOLD)
put(tg, 'P5', 'Odds sum check'); put(tg, 'P6', f'=SUM(C{first}:C{last})', BLACK, '0.0000')

notes = wb.create_sheet('ReadMe')
for i, t in enumerate([
 'Chevron (CVX) model, Sameer Shahzad, built 27 Nov 2026 from the public repo github.com/brexitmiyagi/cvx-windfall-2022-mirror.',
 'Change blue cells on Inputs. B6 (discount rate) has a drop-down: 6.26% (price-implied), 7.00% (base), 7.68% (CAPM).',
 'B9 turns Chevron\'s growth plan on (1) or off (0).',
 'FairValue: free cash flow at the strip 2027-2030, terminal value at the growth rate.',
 'Target: each Dec 2028 Brent outcome from CME options odds, valued at end-2027 (half DCF from 2028, half 2028 cash at the 5.9% yield).',
 'Free cash flow = 4 x (constant + Brent x slope + post-Hess) x volume growth + 4 x crack x slope - capex (+ plan uplift).',
 'Capex = $18bn at Brent $70 or below, $21bn at $90 or above, straight line between.',
 'Odds are risk-neutral, read from WTI options and moved to Brent with the futures spread. Not investment advice.'], start=1):
    put(notes, f'A{i}', t)
notes.column_dimensions['A'].width = 120
wb.save(OUT)
print('saved', os.path.relpath(OUT, os.path.join(HERE, '..')))
