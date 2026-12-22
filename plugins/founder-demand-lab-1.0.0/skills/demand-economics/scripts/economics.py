#!/usr/bin/env python3
"""Offline, conservative, unit-explicit business scenario calculator. Not evidence."""
from __future__ import annotations
import argparse
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
import json
from pathlib import Path

def nonneg(obj, key, upper=None):
    v = obj.get(key)
    if v is None: return None
    if type(v) is not int or v < 0 or (upper is not None and v > upper):
        raise ValueError(f"{key}: expected nonnegative integer" + (f" <= {upper}" if upper is not None else ""))
    return Decimal(v)

def all_known(*xs): return all(x is not None for x in xs)
def safe_div(n,d): return n/d if all_known(n,d) and d>0 else None
def rint(x): return int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP)) if x is not None else None
def rratio(x): return str(x.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)) if x is not None else None
def ceiling(x): return int(x.to_integral_value(rounding=ROUND_CEILING)) if x is not None else None
def calc(o):
    if not isinstance(o,dict): raise ValueError("input must be a JSON object")
    mode=o.get("mode")
    if mode not in {"subscription","one_off","ads"}: raise ValueError("mode must be subscription, one_off, or ads")
    currency=o.get("currency")
    if not isinstance(currency,str) or len(currency)!=3 or not currency.isalpha(): raise ValueError("currency must be 3-letter code")
    fix=nonneg(o,"fixed_cost_per_period_cents")
    result={"mode":mode,"currency":currency.upper(),"period":o.get("period","month"),"input_kind":o.get("input_kind","unknown"),"notice":"Scenario arithmetic only; verify costs, evidence, time units and revenue definition. Null means unknown, inapplicable or nonpositive denominator."}
    if mode in {"subscription","one_off"}:
        if mode=="subscription" and result["period"]!="month": raise ValueError("subscription period must be month; normalize annual recognized revenue and costs first")
        rev=nonneg(o,"net_revenue_per_unit_cents")
        var=nonneg(o,"variable_cost_per_unit_cents")
        units=nonneg(o,"units_per_period")
        acq=nonneg(o,"acquisition_cash_cents")
        labor=nonneg(o,"acquisition_labor_and_overhead_cents")
        num=nonneg(o,"new_paying_customers")
        margin_target=nonneg(o,"target_margin_bps",10000)
        contribution=rev-var if all_known(rev,var) else None
        margin=safe_div(contribution,rev)
        cash_cac=safe_div(acq,num)
        full_cac=safe_div(acq+labor if all_known(acq,labor) else None,num)
        after_fixed=contribution*units-fix if all_known(contribution,units,fix) else None
        result.update(
            unit="payer-month" if mode=="subscription" else "transaction",
            net_revenue_per_unit_cents=rint(rev), variable_cost_per_unit_cents=rint(var),
            contribution_per_unit_cents=rint(contribution),
            contribution_margin_fraction=rratio(margin),
            max_variable_cost_at_target_margin_cents=(int(rev*(1-margin_target/10000)) if all_known(rev,margin_target) else None),
            break_even_units_per_period=ceiling(safe_div(fix,contribution)),
            net_revenue_per_period_cents=rint(rev*units if all_known(rev,units) else None),
            contribution_after_fixed_before_acquisition_cents=rint(after_fixed),
            net_after_fixed_and_acquisition_cash_cents=rint(after_fixed-acq if all_known(after_fixed,acq) else None),
            cash_cac_cents=rint(cash_cac), fully_loaded_cac_cents=rint(full_cac),
            cash_payback_months=rratio(safe_div(cash_cac,contribution)) if mode=="subscription" else None,
            first_transaction_contribution_after_cash_cac_cents=rint(contribution-cash_cac if mode=="one_off" and all_known(contribution,cash_cac) else None),
            actual_new_paying_customers=rint(num), acquisition_cash_cents=rint(acq),
            no_positive_unit_contribution=(contribution<=0 if contribution is not None else None)
        )
    else:
        views=nonneg(o,"total_pageviews_per_period")
        rpm=nonneg(o,"net_page_rpm_cents")
        cost_rpm=nonneg(o,"variable_cost_per_1000_total_views_cents")
        share=nonneg(o,"eligible_share_bps",10000)
        basis=o.get("rpm_basis")
        if basis not in {"total","eligible"}: raise ValueError("ads rpm_basis must be total or eligible")
        if basis=="total" and share is not None: raise ValueError("omit eligible_share_bps with total RPM to avoid double counting")
        effective=rpm if basis=="total" else rpm*share/10000 if all_known(rpm,share) else None
        per1000=effective-cost_rpm if all_known(effective,cost_rpm) else None
        revenue=views*effective/1000 if all_known(views,effective) else None
        contrib=views*per1000/1000 if all_known(views,per1000) else None
        profit=contrib-fix if all_known(contrib,fix) else None
        result.update(
            effective_net_page_rpm_cents=rint(effective), contribution_per_1000_total_views_cents=rint(per1000),
            net_ad_revenue_per_period_cents=rint(revenue), contribution_before_fixed_cents=rint(contrib),
            contribution_after_fixed_before_acquisition_cents=rint(profit),
            break_even_total_views_per_period=ceiling(safe_div(fix*1000 if fix is not None else None,per1000)),
            no_positive_view_contribution=(per1000<=0 if per1000 is not None else None)
        )
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path,help="JSON object; null/omitted unknown inputs; money integer cents")
    p.add_argument("--out",type=Path,help="Optional result JSON path, otherwise print")
    args=p.parse_args()
    try: result=calc(json.loads(args.input.read_text(encoding="utf-8")))
    except (ValueError, OSError, json.JSONDecodeError) as e: p.error(str(e))
    s=json.dumps(result,indent=2)+"\n"
    if args.out: args.out.write_text(s,encoding="utf-8")
    else: print(s,end="")
if __name__=="__main__": main()
