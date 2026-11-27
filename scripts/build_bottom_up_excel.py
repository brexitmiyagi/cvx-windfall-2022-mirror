# Client workbook for the bottom-up model (CVX_bottom_up_model.xlsx). Every output is a formula on the Inputs sheet,
# so a client can change the oil strip, cracks, costs or the discount rate and the target re-prices.
# Matches bottom_up_model.py / valuation_transparency.py (single-path target at the strip).
import os, sys, io, contextlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import bottom_up_model as bu
m = bu.m
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'results', 'CVX_bottom_up_model.xlsx')
BLUE, BLACK, BOLD = Font(name='Arial', color='0000FF'), Font(name='Arial'), Font(name='Arial', bold=True)
YEL = PatternFill('solid', fgColor='FFFF00')
wb = Workbook(); ws = wb.active; ws.title = 'Inputs'
def put(sh, c, v, f=BLACK, fmt=None, fill=None):
    sh[c] = v; sh[c].font = f
    if fmt: sh[c].number_format = fmt
    if fill: sh[c].fill = fill
put(ws, 'A1', 'Chevron (CVX) bottom-up model. Blue = input, yellow = key assumption. Sources in column C.', BOLD)
I = [
 ('price', 'Share price 27 Nov 2026 ($)', 213.60, '$0.00', 'Seeking Alpha quote page'),
 ('sh', 'Shares (m)', float(m.SH), '#,##0.00', '10-Q, 30 Sep 2026'),
 ('div', 'Dividend next 12 months ($)', 7.12, '$0.00', '4 x $1.78'),
 ('r', 'Cost of equity', 0.07, '0.00%', "Chevron's own 2016-2025 median implied rate"),
 ('g', 'Growth after 2030', float(m.G), '0.0%', 'assumption'),
 ('y59', 'Free-cash yield for the 2028 leg', 0.059, '0.0%', 'Chevron 2025 FCF / 2025 average market value (valuation_transparency.py)'),
 ('ivol', 'International liquids (kbd)', bu.vol['intl_liq_kbd'], '0.0', '10-Q, 9M 2026 average'),
 ('igas', 'International gas (mmcfd)', bu.vol['intl_gas_mmcfd'], '0.0', 'same'),
 ('uvol', 'US liquids (kbd)', bu.vol['us_liq_kbd'], '0.0', 'same'),
 ('ugas', 'US gas (mmcfd)', bu.vol['us_gas_mmcfd'], '0.0', 'same'),
 ('idisc', 'International liquids vs Brent ($/bbl)', bu.INTL_DISC, '0.00', '2023-2025 mean (spot_or_futures_fit.py)'),
 ('udisc', 'US liquids vs WTI ($/bbl)', bu.US_DISC, '0.00', '2023-2025 mean'),
 ('lnga', 'Intl gas: constant ($/mcf)', bu.LNG_A, '0.00', 'lng_lag.py, 3-month oil link'),
 ('lngs', 'Intl gas: per $1 Brent', bu.LNG_S, '0.0000', 'same'),
 ('ugp', 'US gas realisation ($/mcf)', bu.us_gas, '0.00', '2026 average'),
 ('u0', 'Upstream fit: constant ($bn/qtr)', float(bu.cu[0]), '0.0000', '12 quarters, bottom_up_model.py'),
 ('u1', 'Upstream fit: per $1bn revenue', float(bu.cu[1]), '0.0000', 'same'),
 ('u2', 'Upstream fit: post-Hess ($bn/qtr)', float(bu.cu[2]), '0.0000', 'same'),
 ('d0', 'Downstream fit: constant ($bn/qtr)', float(bu.cd[0]), '0.0000', 'NY and Gulf Coast cracks, r2 0.96'),
 ('d1', 'Downstream fit: per $1 NY crack', float(bu.cd[1]), '0.0000', 'same'),
 ('d2', 'Downstream fit: per $1 Gulf Coast crack', float(bu.cd[2]), '0.0000', 'same'),
 ('gcny', 'Gulf Coast minus NY crack ($)', float(bu.GC_OVER_NY), '0.00', '2023-2026 average'),
 ('oth', 'Corporate and other ($bn/qtr)', float(bu.other), '0.000', '2025-2026 average'),
 ('dda', 'DD&A ($bn/yr)', float(bu.DDA), '0.0', '9M 2026 annualised, SEC XBRL'),
 ('cx70', 'Capex at $70 Brent ($bn)', 18.0, '0.0', 'rule'),
 ('cx90', 'Capex at $90 Brent ($bn)', 21.0, '0.0', 'rule'),
 ('cx50', 'Capex at $50 Brent and below ($bn)', 14.0, '0.0', 'Chevron spent $13.4-14.1bn in 2017-2019'),
 ('opx', 'Opex saving per $1 Brent below $70 ($bn pre-tax)', 0.075, '0.000', 'SEC XBRL operating costs 2014-16 and 2019-20'),
 ('tax', 'After-tax share of opex saving', 0.7, '0%', 'assumption'),
 ('vg', 'Volume growth per year to 2030', 0.025, '0.0%', 'Chevron guides 2-3%'),
]
N = {}
for i, (k, lab, v, fmt, src) in enumerate(I, start=3):
    put(ws, f'A{i}', lab); put(ws, f'B{i}', v, BLUE, fmt, YEL if k in ('r', 'cx70') else None); put(ws, f'C{i}', src); N[k] = f'Inputs!$B${i}'
r0 = 3 + len(I) + 1
put(ws, f'A{r0}', 'Year', BOLD); put(ws, f'B{r0}', 'Brent strip ($)', BOLD); put(ws, f'C{r0}', 'NY 2-1-1 crack ($)', BOLD); put(ws, f'D{r0}', 'Brent-WTI spread ($)', BOLD)
YR = {}
for j, y in enumerate(m.YEARS):
    rr = r0 + 1 + j; YR[y] = rr
    put(ws, f'A{rr}', str(y)); put(ws, f'B{rr}', m.STRIP[y], BLUE, '$0.00'); put(ws, f'C{rr}', m.CRACK[y], BLUE, '$0.00'); put(ws, f'D{rr}', bu.BW[y], BLUE, '$0.00')
put(ws, f'A{r0 + 6}', 'Strip and spreads: CME settlements 25 Nov 2026. Cracks 2027-28 CME, 2029-30 my assumption.')
ws.column_dimensions['A'].width = 48; ws.column_dimensions['B'].width = 14; ws.column_dimensions['C'].width = 60

md = wb.create_sheet('Model')
hdr = ['Year', 'Brent', 'Crack', 'Volume factor', 'Upstream revenue ($bn)', 'Upstream earnings', 'Downstream earnings', 'Corporate', 'Opex response', 'Earnings ($bn)', 'Capex ($bn)', 'Free cash ($bn)', 'EPS ($)']
for k, h in enumerate(hdr): put(md, f'{chr(65 + k)}1', h, BOLD)
for j, y in enumerate(m.YEARS):
    r = 2 + j; ir = YR[y]
    md[f'A{r}'] = str(y)
    md[f'B{r}'] = f'=Inputs!B{ir}'; md[f'C{r}'] = f'=Inputs!C{ir}'
    md[f'D{r}'] = f'=(1+{N["vg"]})^({min(y, 2030)}-2026)'
    md[f'E{r}'] = (f'=365*D{r}*({N["ivol"]}*(B{r}+{N["idisc"]})+{N["igas"]}*({N["lnga"]}+{N["lngs"]}*B{r})'
                   f'+{N["uvol"]}*(B{r}-Inputs!D{ir}+{N["udisc"]})+{N["ugas"]}*{N["ugp"]})/1000000')
    md[f'F{r}'] = f'=4*{N["u0"]}+{N["u1"]}*E{r}+4*{N["u2"]}'
    md[f'G{r}'] = f'=4*({N["d0"]}+{N["d1"]}*C{r}+{N["d2"]}*(C{r}+{N["gcny"]}))'
    md[f'H{r}'] = f'=4*{N["oth"]}'
    md[f'I{r}'] = f'={N["tax"]}*{N["opx"]}*MAX(70-B{r},0)'
    md[f'J{r}'] = f'=F{r}+G{r}+H{r}+I{r}'
    md[f'K{r}'] = f'=IF(B{r}>=70,{N["cx70"]}+({N["cx90"]}-{N["cx70"]})*MIN((B{r}-70)/20,1),{N["cx70"]}-({N["cx70"]}-{N["cx50"]})*MIN((70-B{r})/20,1))'
    md[f'L{r}'] = f'=J{r}+{N["dda"]}-K{r}'
    md[f'M{r}'] = f'=J{r}/{N["sh"]}*1000'
    for c in 'BC': md[f'{c}{r}'].number_format = '$0.00'
    for c in 'DEFGHIJKL': md[f'{c}{r}'].number_format = '0.00'
    md[f'M{r}'].number_format = '$0.00'
for c in 'ABCDEFGHIJKLM': md.column_dimensions[c].width = 16

va = wb.create_sheet('Valuation')
put(va, 'A1', 'Target at the strip (single path): half DCF from 2028, half 2028 free cash at the 5.9% yield', BOLD)
put(va, 'A3', 'PV of 2028-2030 free cash ($bn)'); va['B3'] = f'=Model!L3/(1+{N["r"]})+Model!L4/(1+{N["r"]})^2+Model!L5/(1+{N["r"]})^3'
put(va, 'A4', 'Terminal value at 2030 ($bn)'); va['B4'] = f'=Model!L5*(1+{N["g"]})/({N["r"]}-{N["g"]})'
put(va, 'A5', 'PV of terminal value ($bn)'); va['B5'] = f'=B4/(1+{N["r"]})^3'
put(va, 'A6', 'DCF leg ($/share)'); va['B6'] = f'=(B3+B5)/{N["sh"]}*1000'
put(va, 'A7', 'Terminal share of DCF'); va['B7'] = '=B5/(B3+B5)'
put(va, 'A8', 'Yield leg ($/share)'); va['B8'] = f'=Model!L3/{N["y59"]}/{N["sh"]}*1000'
put(va, 'A9', 'Single-path 12-month target ($/share)', BOLD); va['B9'] = '=(B6+B8)/2'
put(va, 'A10', 'Return with dividend'); va['B10'] = f'=(B9+{N["div"]})/{N["price"]}-1'
put(va, 'A12', 'Note: the published target (~$212) weights every December 2028 Brent outcome by CME options odds (rating_and_target.py); this sheet is the single strip path.')
for c, f in (('B3', '0.0'), ('B4', '0.0'), ('B5', '0.0'), ('B6', '$0.00'), ('B7', '0%'), ('B8', '$0.00'), ('B9', '$0.00'), ('B10', '0.0%')): va[c].number_format = f
va.column_dimensions['A'].width = 44; va.column_dimensions['B'].width = 14
wb.save(OUT); print('saved', os.path.relpath(OUT, os.path.join(HERE, '..')))
