import pandas as pd
import numpy as np

# Global Country Tech Hub Profiles
COUNTRIES = {
    "Singapore": {"currency": "SGD", "usd_rate": 1.35},
    "United States (San Francisco)": {"currency": "USD", "usd_rate": 1.0},
    "United States (New York)": {"currency": "USD", "usd_rate": 1.0},
    "Indonesia (Jakarta)": {"currency": "IDR", "usd_rate": 16000.0},
    "Germany (Berlin)": {"currency": "EUR", "usd_rate": 0.92},
    "United Kingdom (London)": {"currency": "GBP", "usd_rate": 0.78},
    "Japan (Tokyo)": {"currency": "JPY", "usd_rate": 155.0}
}

ROLES = ["Software Engineer", "Data Scientist", "Product Manager", "Data Analyst"]

def get_global_salary_data() -> pd.DataFrame:
    """
    Returns a dataframe of typical base gross annual salaries in USD.
    """
    salaries = [
        # US SF
        {"country": "United States (San Francisco)", "role": "Software Engineer", "median_salary": 165000},
        {"country": "United States (San Francisco)", "role": "Data Scientist", "median_salary": 155000},
        {"country": "United States (San Francisco)", "role": "Product Manager", "median_salary": 170000},
        {"country": "United States (San Francisco)", "role": "Data Analyst", "median_salary": 105000},
        # US NY
        {"country": "United States (New York)", "role": "Software Engineer", "median_salary": 155000},
        {"country": "United States (New York)", "role": "Data Scientist", "median_salary": 145000},
        {"country": "United States (New York)", "role": "Product Manager", "median_salary": 160000},
        {"country": "United States (New York)", "role": "Data Analyst", "median_salary": 100000},
        # Singapore
        {"country": "Singapore", "role": "Software Engineer", "median_salary": 90000},
        {"country": "Singapore", "role": "Data Scientist", "median_salary": 85000},
        {"country": "Singapore", "role": "Product Manager", "median_salary": 95000},
        {"country": "Singapore", "role": "Data Analyst", "median_salary": 60000},
        # Germany Berlin
        {"country": "Germany (Berlin)", "role": "Software Engineer", "median_salary": 82000},
        {"country": "Germany (Berlin)", "role": "Data Scientist", "median_salary": 80000},
        {"country": "Germany (Berlin)", "role": "Product Manager", "median_salary": 85000},
        {"country": "Germany (Berlin)", "role": "Data Analyst", "median_salary": 58000},
        # UK London
        {"country": "United Kingdom (London)", "role": "Software Engineer", "median_salary": 88000},
        {"country": "United Kingdom (London)", "role": "Data Scientist", "median_salary": 85000},
        {"country": "United Kingdom (London)", "role": "Product Manager", "median_salary": 92000},
        {"country": "United Kingdom (London)", "role": "Data Analyst", "median_salary": 60000},
        # Japan Tokyo
        {"country": "Japan (Tokyo)", "role": "Software Engineer", "median_salary": 68000},
        {"country": "Japan (Tokyo)", "role": "Data Scientist", "median_salary": 65000},
        {"country": "Japan (Tokyo)", "role": "Product Manager", "median_salary": 72000},
        {"country": "Japan (Tokyo)", "role": "Data Analyst", "median_salary": 48000},
        # Indonesia Jakarta
        {"country": "Indonesia (Jakarta)", "role": "Software Engineer", "median_salary": 22000},
        {"country": "Indonesia (Jakarta)", "role": "Data Scientist", "median_salary": 20000},
        {"country": "Indonesia (Jakarta)", "role": "Product Manager", "median_salary": 24000},
        {"country": "Indonesia (Jakarta)", "role": "Data Analyst", "median_salary": 14000}
    ]
    return pd.DataFrame(salaries)

def get_cost_of_living_indices() -> dict:
    """
    Returns cost-of-living index offsets relative to NYC (100.0) 
    along with base monthly dollar costs.
    """
    return {
        "United States (New York)": {
            "col_index": 100.0, "rent_index": 100.0, "ppp_index": 100.0,
            "monthly_living_ex_rent": 1500, "monthly_rent_1bed": 3800
        },
        "United States (San Francisco)": {
            "col_index": 98.0, "rent_index": 94.0, "ppp_index": 105.0,
            "monthly_living_ex_rent": 1600, "monthly_rent_1bed": 3200
        },
        "Singapore": {
            "col_index": 86.0, "rent_index": 88.0, "ppp_index": 84.0,
            "monthly_living_ex_rent": 1150, "monthly_rent_1bed": 3000
        },
        "Germany (Berlin)": {
            "col_index": 66.0, "rent_index": 38.0, "ppp_index": 88.0,
            "monthly_living_ex_rent": 980, "monthly_rent_1bed": 1400
        },
        "United Kingdom (London)": {
            "col_index": 80.0, "rent_index": 68.0, "ppp_index": 85.0,
            "monthly_living_ex_rent": 1150, "monthly_rent_1bed": 2400
        },
        "Japan (Tokyo)": {
            "col_index": 52.0, "rent_index": 32.0, "ppp_index": 72.0,
            "monthly_living_ex_rent": 880, "monthly_rent_1bed": 1100
        },
        "Indonesia (Jakarta)": {
            "col_index": 30.0, "rent_index": 12.0, "ppp_index": 45.0,
            "monthly_living_ex_rent": 420, "monthly_rent_1bed": 400
        }
    }

def calculate_net_pay(gross_usd: float, country: str) -> float:
    """
    Calculates net take-home annual pay in USD based on simplified progressive tax formulas
    and mandatory social/health contributions for the country profile.
    """
    if gross_usd <= 0:
        return 0.0
        
    rate = COUNTRIES[country]["usd_rate"]
    gross_local = gross_usd * rate
    
    tax_local = 0.0
    soc_local = 0.0
    
    if country == "Singapore":
        # Foreigners flat health levy
        soc_local = gross_local * 0.02
        # Progressive tax in SGD
        # Brackets: 0-20k (0%), 20-30k (2%), 30-40k (3.5%), 40-80k (7%), 80-120k (11.5%), 120-160k (15%), 160-200k (18%), 200k+ (20%)
        brackets = [
            (20000, 0.0),
            (10000, 0.02),
            (10000, 0.035),
            (40000, 0.07),
            (40000, 0.115),
            (40000, 0.15),
            (40000, 0.18),
            (float('inf'), 0.20)
        ]
        temp_gross = gross_local
        for limit, pct in brackets:
            if temp_gross > limit:
                tax_local += limit * pct
                temp_gross -= limit
            else:
                tax_local += temp_gross * pct
                break
                
    elif country == "United States (San Francisco)":
        # Progressive US Federal + CA State + flat FICA (approximate)
        # 7.65% flat social security (FICA) up to 168k USD
        soc_local = min(gross_local, 168600) * 0.0765
        
        # Progressive tax
        brackets = [
            (15000, 0.10),
            (35000, 0.20),
            (50000, 0.28),
            (100000, 0.36),
            (float('inf'), 0.42)
        ]
        temp_gross = gross_local
        for limit, pct in brackets:
            if temp_gross > limit:
                tax_local += limit * pct
                temp_gross -= limit
            else:
                tax_local += temp_gross * pct
                break
                
    elif country == "United States (New York)":
        # Progressive US Federal + NY State (approximate)
        soc_local = min(gross_local, 168600) * 0.0765
        
        brackets = [
            (15000, 0.10),
            (35000, 0.18),
            (50000, 0.26),
            (100000, 0.34),
            (float('inf'), 0.40)
        ]
        temp_gross = gross_local
        for limit, pct in brackets:
            if temp_gross > limit:
                tax_local += limit * pct
                temp_gross -= limit
            else:
                tax_local += temp_gross * pct
                break
                
    elif country == "Indonesia (Jakarta)":
        # flat BPJS social security limit (~350k IDR per month)
        soc_local = min(gross_local, 12 * 10000000) * 0.03
        
        # Progressive tax in IDR
        # 0-60M (5%), 60-250M (15%), 250-500M (25%), 500M-5B (30%), 5B+ (35%)
        brackets = [
            (60000000, 0.05),
            (190000000, 0.15),
            (250000000, 0.25),
            (4500000000, 0.30),
            (float('inf'), 0.35)
        ]
        temp_gross = gross_local
        for limit, pct in brackets:
            if temp_gross > limit:
                tax_local += limit * pct
                temp_gross -= limit
            else:
                tax_local += temp_gross * pct
                break
                
    elif country == "Germany (Berlin)":
        # Social security in Germany: approx 20% capped at 85k EUR
        soc_local = min(gross_local, 85000) * 0.20
        
        # Progressive income tax in EUR
        # Under 11600 (0%), 11600-66760 (14-42%), 66760+ (42%)
        if gross_local <= 11600:
            tax_local = 0.0
        elif gross_local <= 66760:
            # Linear progressive formula approximation
            progress_ratio = (gross_local - 11600) / (66760 - 11600)
            avg_rate = 0.14 + (0.28 * 0.5 * progress_ratio) # average rate increases linearly
            tax_local = (gross_local - 11600) * avg_rate
        else:
            # 42% on income above 11.6k, up to 66k average is approx 28%
            tax_local = (66760 - 11600) * 0.28 + (gross_local - 66760) * 0.42
            
    elif country == "United Kingdom (London)":
        # NI (National Insurance): 8% up to 50k GBP, 2% above
        if gross_local > 12570:
            ni_base = min(gross_local, 50270) - 12570
            soc_local += max(0, ni_base) * 0.08
            if gross_local > 50270:
                soc_local += (gross_local - 50270) * 0.02
                
        # Income Tax in GBP
        brackets = [
            (12570, 0.0),
            (37700, 0.20),
            (74870, 0.40),
            (float('inf'), 0.45)
        ]
        temp_gross = gross_local
        for limit, pct in brackets:
            if temp_gross > limit:
                tax_local += limit * pct
                temp_gross -= limit
            else:
                tax_local += temp_gross * pct
                break
                
    elif country == "Japan (Tokyo)":
        # Health & Pension (flat ~14% capped at 10M JPY)
        soc_local = min(gross_local, 10000000) * 0.14
        
        # Progressive income tax + 10% Local Resident Tax
        brackets = [
            (1950000, 0.05),
            (1350000, 0.10),
            (3650000, 0.20),
            (2050000, 0.23),
            (9000000, 0.33),
            (22000000, 0.40),
            (float('inf'), 0.45)
        ]
        temp_gross = gross_local
        for limit, pct in brackets:
            if temp_gross > limit:
                tax_local += limit * pct
                temp_gross -= limit
            else:
                tax_local += temp_gross * pct
                break
        
        # Local Resident Tax
        tax_local += gross_local * 0.10
        
    net_local = gross_local - tax_local - soc_local
    net_usd = net_local / rate
    return round(max(0.0, net_usd), 2)

def evaluate_relocation_offer(
    current_country: str, 
    current_gross_usd: float, 
    target_country: str, 
    offer_gross_usd: float,
    custom_rent_usd: float = None,
    custom_living_usd: float = None
) -> dict:
    """
    Evaluates net discretionary monthly savings between a current role 
    and a relocation offer target.
    """
    indices = get_cost_of_living_indices()
    
    # 1. Current metrics
    current_net_annual = calculate_net_pay(current_gross_usd, current_country)
    current_net_monthly = current_net_annual / 12.0
    
    curr_costs = indices[current_country]
    curr_monthly_rent = curr_costs["monthly_rent_1bed"]
    curr_monthly_living = curr_costs["monthly_living_ex_rent"]
    curr_total_expenses = curr_monthly_rent + curr_monthly_living
    
    current_savings_monthly = current_net_monthly - curr_total_expenses
    
    # 2. Target metrics
    target_net_annual = calculate_net_pay(offer_gross_usd, target_country)
    target_net_monthly = target_net_annual / 12.0
    
    targ_costs = indices[target_country]
    targ_monthly_rent = custom_rent_usd if custom_rent_usd is not None else targ_costs["monthly_rent_1bed"]
    targ_monthly_living = custom_living_usd if custom_living_usd is not None else targ_costs["monthly_living_ex_rent"]
    targ_total_expenses = targ_monthly_rent + targ_monthly_living
    
    target_savings_monthly = target_net_monthly - targ_total_expenses
    
    # Adjust target savings by purchasing power difference relative to current country
    # This evaluates what the target savings are worth in the current country
    current_ppp = curr_costs["ppp_index"]
    target_ppp = targ_costs["ppp_index"]
    
    # Purchasing Power Adjusted savings in current terms
    adjusted_savings_monthly = target_savings_monthly * (current_ppp / target_ppp) if target_ppp > 0 else target_savings_monthly
    
    # 3. Decision Status Logic
    savings_diff = target_savings_monthly - current_savings_monthly
    pct_savings_diff = (savings_diff / abs(current_savings_monthly)) * 100 if current_savings_monthly != 0 else 0.0
    
    if target_savings_monthly <= 0:
        status = "Not Recommended (Financial Deficit)"
        description = f"Relocating to {target_country} will result in a negative monthly budget (-${abs(target_savings_monthly):,.0f}/month) due to high local rents and taxes."
    elif savings_diff < -150:
        status = "Not Recommended (Financial Downgrade)"
        description = f"Although you may see a change in gross salary, high taxes and costs of living in {target_country} will reduce your monthly savings potential by ${abs(savings_diff):,.0f} (-{abs(pct_savings_diff):.1f}%)."
    elif savings_diff > 150:
        if adjusted_savings_monthly > current_savings_monthly * 1.10:
            status = "Highly Recommended"
            description = f"Moving to {target_country} increases your discretionary monthly savings by ${savings_diff:,.0f} (+{pct_savings_diff:.1f}%), expanding your real purchasing power significantly."
        else:
            status = "Recommended"
            description = f"Moving to {target_country} increases your monthly savings by ${savings_diff:,.0f} (+{pct_savings_diff:.1f}%), but some gains are offset by local currency purchasing power rates."
    else:
        status = "Neutral Transfer"
        description = f"The net savings in {target_country} are roughly equivalent to your current setup (difference of ${savings_diff:,.0f}/month)."
        
    return {
        "current_net_monthly": round(current_net_monthly, 2),
        "current_expenses": round(curr_total_expenses, 2),
        "current_savings": round(current_savings_monthly, 2),
        "target_net_monthly": round(target_net_monthly, 2),
        "target_expenses": round(targ_total_expenses, 2),
        "target_savings": round(target_savings_monthly, 2),
        "adjusted_savings": round(adjusted_savings_monthly, 2),
        "savings_diff": round(savings_diff, 2),
        "pct_diff": round(pct_savings_diff, 1),
        "status": status,
        "description": description
    }
