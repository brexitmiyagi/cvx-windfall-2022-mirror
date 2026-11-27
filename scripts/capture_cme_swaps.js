// Daily capture of CME's Dated Brent (Platts) financial futures (product 5081) and Brent (ICE calendar
// swap) financial futures (product 4710). Run in a browser tab on www.cmegroup.com (the settlements
// API only answers same-origin requests). CME shows about five trade dates, so run it at least weekly.
// Output: CSV rows trade_date,contract_month,dated_swap,calendar_swap to append to
// data/cme_dated_vs_front_month_swaps.csv (skip dates already in the file).
(async () => {
  const get = (id, d) => fetch(`/CmeWS/mvc/Settlements/Futures/Settlements/${id}/FUT?strategy=DEFAULT&tradeDate=${d}&pageSize=50`).then(r => r.json());
  const dates = await fetch('/CmeWS/mvc/Settlements/Futures/TradeDate/5081').then(r => r.json());
  const rows = [];
  for (const [d, status] of dates) {
    if (status !== 'Final') continue;
    const [a, b] = await Promise.all([get(5081, d), get(4710, d)]);
    const cal = {}; (b.settlements || []).forEach(s => cal[s.month] = s.settle);
    for (const s of (a.settlements || []).slice(0, 12)) {
      if (cal[s.month] && s.settle !== '-') {
        const [m, dd, y] = d.split('/');
        rows.push([`${y}-${m}-${dd}`, s.month, s.settle, cal[s.month]].join(','));
      }
    }
  }
  return rows.join('\n');
})();
